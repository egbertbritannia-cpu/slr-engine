from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Union


@dataclass(frozen=True, slots=True)
class TermNode:
    value: str
    quoted: bool = False


@dataclass(frozen=True, slots=True)
class FieldTermNode:
    field: str
    value: str
    quoted: bool = False


@dataclass(frozen=True, slots=True)
class NotNode:
    operand: BooleanNode


@dataclass(frozen=True, slots=True)
class AndNode:
    left: BooleanNode
    right: BooleanNode


@dataclass(frozen=True, slots=True)
class OrNode:
    left: BooleanNode
    right: BooleanNode


@dataclass(frozen=True, slots=True)
class NearNode:
    left: BooleanNode
    right: BooleanNode
    distance: int


BooleanNode = Union[TermNode, FieldTermNode, NotNode, AndNode, OrNode, NearNode]


@dataclass(frozen=True, slots=True)
class _Token:
    kind: str  # LPAREN, RPAREN, AND, OR, NOT, NEAR, QUOTED, FIELD_TERM, WORD
    value: str
    pos: int
    field: str | None = None
    quoted: bool = False
    distance: int | None = None


class BooleanSyntaxError(ValueError):
    pass


_FIELD_NAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_-]*$")
_NEAR_RE = re.compile(r"^NEAR/(\d+)$", re.I)


def _scan_quoted(query: str, start: int) -> tuple[str, int]:
    i = start + 1
    n = len(query)
    buf: list[str] = []
    closed = False
    while i < n:
        c = query[i]
        if c == "\\" and i + 1 < n and query[i + 1] == '"':
            buf.append('"')
            i += 2
            continue
        if c == '"':
            closed = True
            i += 1
            break
        buf.append(c)
        i += 1
    if not closed:
        raise BooleanSyntaxError(f"Dấu ngoặc kép chưa đóng tại vị trí {start}.")
    phrase = "".join(buf).strip()
    if not phrase:
        raise BooleanSyntaxError(f"Cụm từ trong ngoặc kép rỗng tại vị trí {start}.")
    return phrase, i


def _tokenize(query: str) -> list[_Token]:
    tokens: list[_Token] = []
    i = 0
    n = len(query)
    while i < n:
        ch = query[i]
        if ch.isspace():
            i += 1
            continue
        if ch == "(":
            tokens.append(_Token("LPAREN", "(", i))
            i += 1
            continue
        if ch == ")":
            tokens.append(_Token("RPAREN", ")", i))
            i += 1
            continue
        if ch == '"':
            start = i
            phrase, i = _scan_quoted(query, i)
            tokens.append(_Token("QUOTED", phrase, start, quoted=True))
            continue

        start = i
        while i < n and not query[i].isspace() and query[i] not in ('(', ')', '"'):
            i += 1
        word = query[start:i]
        if word.endswith(":") and i < n and query[i] == '"':
            field = word[:-1]
            if _FIELD_NAME_RE.fullmatch(field):
                phrase, i = _scan_quoted(query, i)
                tokens.append(_Token("FIELD_TERM", phrase, start, field=field, quoted=True))
                continue
        if word in ("AND", "&&"):
            tokens.append(_Token("AND", "AND", start))
        elif word in ("OR", "||"):
            tokens.append(_Token("OR", "OR", start))
        elif word == "NOT":
            tokens.append(_Token("NOT", "NOT", start))
        elif (near_match := _NEAR_RE.fullmatch(word)):
            tokens.append(_Token("NEAR", word.upper(), start, distance=int(near_match.group(1))))
        elif re.match(r"^NEAR/", word, re.I):
            raise BooleanSyntaxError(f"Khoảng cách NEAR không hợp lệ '{word}' tại vị trí {start}.")
        elif ":" in word and "://" not in word:
            field, val = word.split(":", 1)
            if val and _FIELD_NAME_RE.fullmatch(field):
                tokens.append(_Token("FIELD_TERM", val, start, field=field, quoted=False))
            else:
                tokens.append(_Token("WORD", word, start))
        else:
            tokens.append(_Token("WORD", word, start))
    return tokens


class _Parser:
    def __init__(self, tokens: list[_Token]) -> None:
        self.tokens = tokens
        self.pos = 0

    def peek(self) -> _Token | None:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self) -> _Token:
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def parse(self) -> BooleanNode:
        if not self.tokens:
            raise BooleanSyntaxError("Truy vấn Boolean không được để trống.")
        node = self._parse_or()
        if self.peek() is not None:
            tok = self.peek()
            assert tok is not None
            raise BooleanSyntaxError(
                f"Token không hợp lệ '{tok.value}' tại vị trí {tok.pos}."
            )
        return node

    def _parse_or(self) -> BooleanNode:
        node = self._parse_and()
        while (tok := self.peek()) is not None and tok.kind == "OR":
            self.consume()
            if self.peek() is None or self.peek().kind == "RPAREN":
                raise BooleanSyntaxError(f"Thiếu toán hạng sau toán tử OR tại vị trí {tok.pos}.")
            right = self._parse_and()
            node = OrNode(node, right)
        return node

    def _parse_and(self) -> BooleanNode:
        node = self._parse_not()
        while (tok := self.peek()) is not None and tok.kind == "AND":
            self.consume()
            if self.peek() is None or self.peek().kind == "RPAREN":
                raise BooleanSyntaxError(f"Thiếu toán hạng sau toán tử AND tại vị trí {tok.pos}.")
            right = self._parse_not()
            node = AndNode(node, right)
        return node

    def _parse_not(self) -> BooleanNode:
        tok = self.peek()
        if tok is not None and tok.kind == "NOT":
            self.consume()
            if self.peek() is None or self.peek().kind == "RPAREN":
                raise BooleanSyntaxError(f"Thiếu toán hạng sau toán tử NOT tại vị trí {tok.pos}.")
            return NotNode(self._parse_not())
        return self._parse_near()

    def _parse_near(self) -> BooleanNode:
        node = self._parse_primary()
        while (tok := self.peek()) is not None and tok.kind == "NEAR":
            self.consume()
            if self.peek() is None or self.peek().kind == "RPAREN":
                raise BooleanSyntaxError(f"Thiếu toán hạng sau toán tử {tok.value} tại vị trí {tok.pos}.")
            right = self._parse_primary()
            assert tok.distance is not None
            node = NearNode(node, right, tok.distance)
        return node

    def _parse_primary(self) -> BooleanNode:
        tok = self.peek()
        if tok is None:
            raise BooleanSyntaxError("Truy vấn kết thúc đột ngột.")
        if tok.kind == "LPAREN":
            self.consume()
            nxt = self.peek()
            if nxt is not None and nxt.kind == "RPAREN":
                raise BooleanSyntaxError(f"Cặp ngoặc đơn rỗng tại vị trí {tok.pos}.")
            inner = self._parse_or()
            close_tok = self.peek()
            if close_tok is None or close_tok.kind != "RPAREN":
                raise BooleanSyntaxError(f"Thiếu dấu đóng ngoặc ')' cho '(' tại vị trí {tok.pos}.")
            self.consume()
            return inner
        if tok.kind == "QUOTED":
            self.consume()
            return TermNode(tok.value, quoted=True)
        if tok.kind == "FIELD_TERM":
            self.consume()
            assert tok.field is not None
            return FieldTermNode(tok.field, tok.value, quoted=tok.quoted)
        if tok.kind == "WORD":
            words: list[str] = [self.consume().value]
            while (nxt := self.peek()) is not None and nxt.kind == "WORD":
                words.append(self.consume().value)
            joined = " ".join(words)
            return TermNode(joined, quoted=" " in joined)
        raise BooleanSyntaxError(
            f"Toán tử '{tok.value}' đặt sai vị trí tại ký tự {tok.pos}."
        )


def parse_boolean_query(query: str) -> BooleanNode:
    tokens = _tokenize(query.strip())
    return _Parser(tokens).parse()


_UNSUPPORTED_NEAR_TARGETS = {
    "openalex",
    "s2",
    "semanticscholar",
    "pubmed",
    "europepmc",
    "clinicaltrials",
    "clinicaltrialsgov",
}


def _has_near_node(node: BooleanNode) -> bool:
    if isinstance(node, NearNode):
        return True
    if isinstance(node, NotNode):
        return _has_near_node(node.operand)
    if isinstance(node, (AndNode, OrNode)):
        return _has_near_node(node.left) or _has_near_node(node.right)
    return False


def lint_boolean_query(query: str, *, target: str | None = None) -> list[dict]:
    issues: list[dict] = []
    stripped = (query or "").strip()
    if not stripped:
        issues.append({
            "level": "error",
            "code": "empty_query",
            "message": "Truy vấn Boolean không được để trống.",
        })
        return issues

    try:
        tokens = _tokenize(stripped)
    except BooleanSyntaxError as exc:
        issues.append({"level": "error", "code": "syntax_error", "message": str(exc)})
        return issues

    depth = 0
    max_depth = 0
    group_ops: dict[int, set[str]] = {}
    has_unquoted_phrase = False
    for idx, tok in enumerate(tokens):
        if tok.kind == "LPAREN":
            depth += 1
            if depth > max_depth:
                max_depth = depth
        elif tok.kind == "RPAREN":
            group_ops.pop(depth, None)
            depth = max(0, depth - 1)
        elif tok.kind in ("AND", "OR"):
            group_ops.setdefault(depth, set()).add(tok.kind)
        elif tok.kind == "WORD" and idx + 1 < len(tokens) and tokens[idx + 1].kind == "WORD":
            has_unquoted_phrase = True

    try:
        node = _Parser(tokens).parse()
    except BooleanSyntaxError as exc:
        msg = str(exc)
        code = "unbalanced_parens" if "ngoặc" in msg.lower() else "syntax_error"
        issues.append({"level": "error", "code": code, "message": msg})
        return issues

    if has_unquoted_phrase:
        issues.append({
            "level": "warning",
            "code": "unquoted_phrase",
            "message": "Có cụm nhiều từ chưa đặt trong dấu ngoặc kép; nên bọc \"...\" để tránh mơ hồ.",
        })

    # Detect mixed AND / OR at the same parenthesis level (at root or any parsed scope).
    def _has_mixed_ops(n: BooleanNode) -> bool:
        if isinstance(n, OrNode):
            if isinstance(n.left, AndNode) or isinstance(n.right, AndNode):
                return True
            return _has_mixed_ops(n.left) or _has_mixed_ops(n.right)
        if isinstance(n, AndNode):
            return _has_mixed_ops(n.left) or _has_mixed_ops(n.right)
        if isinstance(n, NotNode):
            return _has_mixed_ops(n.operand)
        if isinstance(n, NearNode):
            return _has_mixed_ops(n.left) or _has_mixed_ops(n.right)
        return False

    # Check token-level mixed AND+OR within the same paren group (not separated by explicit parens).
    stack: list[set[str]] = [set()]
    mixed_without_parens = False
    for tok in tokens:
        if tok.kind == "LPAREN":
            stack.append(set())
        elif tok.kind == "RPAREN":
            if len(stack) > 1:
                ops = stack.pop()
                if "AND" in ops and "OR" in ops:
                    mixed_without_parens = True
        elif tok.kind in ("AND", "OR"):
            stack[-1].add(tok.kind)
    if any("AND" in ops and "OR" in ops for ops in stack):
        mixed_without_parens = True
    if mixed_without_parens and _has_mixed_ops(node):
        issues.append({
            "level": "warning",
            "code": "mixed_operators_without_parens",
            "message": "Trộn AND và OR cùng cấp không có ngoặc đơn; nên dùng (...) để rõ thứ tự ưu tiên.",
        })

    if max_depth > 4:
        issues.append({
            "level": "warning",
            "code": "deep_nesting",
            "message": f"Độ sâu lồng ngoặc đơn cao ({max_depth} cấp); có thể làm truy vấn khó kiểm soát.",
        })

    if target and _has_near_node(node):
        norm_target = re.sub(r"[\s._-]+", "", target.strip().lower())
        if norm_target in _UNSUPPORTED_NEAR_TARGETS:
            issues.append({
                "level": "warning",
                "code": "unsupported_near",
                "message": f"Nền tảng {target} không hỗ trợ trực tiếp NEAR/k; sẽ chuyển đổi thành AND.",
            })

    return issues


def _format_term(value: str, quoted: bool) -> str:
    if quoted or " " in value:
        escaped = value.replace('"', '\\"')
        return f'"{escaped}"'
    return value


def to_s2(node: BooleanNode) -> str:
    if isinstance(node, TermNode):
        return _format_term(node.value, node.quoted)
    if isinstance(node, FieldTermNode):
        return _format_term(node.value, node.quoted)
    if isinstance(node, NotNode):
        inner = to_s2(node.operand)
        if isinstance(node.operand, (AndNode, OrNode, NearNode)):
            return f"-({inner})"
        return f"-{inner}"
    if isinstance(node, AndNode):
        left = _wrap_if_or_s2(node.left)
        right = _wrap_if_or_s2(node.right)
        return f"{left} + {right}"
    if isinstance(node, NearNode):
        left = _wrap_if_or_s2(node.left)
        right = _wrap_if_or_s2(node.right)
        return f"{left} + {right}"
    if isinstance(node, OrNode):
        return f"{to_s2(node.left)} | {to_s2(node.right)}"
    raise TypeError(f"Unsupported AST node: {type(node)}")


def _wrap_if_or_s2(node: BooleanNode) -> str:
    rendered = to_s2(node)
    if isinstance(node, OrNode):
        return f"({rendered})"
    return rendered


def _wrap_child(node: BooleanNode, renderer, wrap_types: tuple[type, ...]) -> str:
    rendered = renderer(node)
    if isinstance(node, wrap_types):
        return f"({rendered})"
    return rendered


def to_openalex(node: BooleanNode) -> str:
    if isinstance(node, TermNode):
        return _format_term(node.value, node.quoted)
    if isinstance(node, FieldTermNode):
        return _format_term(node.value, node.quoted)
    if isinstance(node, NotNode):
        inner = _wrap_child(node.operand, to_openalex, (AndNode, OrNode, NearNode))
        return f"NOT {inner}"
    if isinstance(node, (AndNode, NearNode)):
        left = _wrap_child(node.left, to_openalex, (OrNode,))
        right = _wrap_child(node.right, to_openalex, (OrNode,))
        return f"{left} AND {right}"
    if isinstance(node, OrNode):
        return f"{to_openalex(node.left)} OR {to_openalex(node.right)}"
    raise TypeError(f"Unsupported AST node: {type(node)}")


_PUBMED_FIELDS = {
    "TI": "Title",
    "TITLE": "Title",
    "AB": "Abstract",
    "ABS": "Abstract",
    "ABSTRACT": "Abstract",
    "TIAB": "Title/Abstract",
    "TITLE-ABS": "Title/Abstract",
    "AU": "Author",
    "AUTHOR": "Author",
    "MESH": "MeSH Terms",
    "MH": "MeSH Terms",
    "KW": "Other Term",
}


def to_pubmed(node: BooleanNode) -> str:
    if isinstance(node, TermNode):
        return _format_term(node.value, node.quoted)
    if isinstance(node, FieldTermNode):
        tag = _PUBMED_FIELDS.get(node.field.upper(), node.field)
        return f"{_format_term(node.value, node.quoted)}[{tag}]"
    if isinstance(node, NotNode):
        inner = _wrap_child(node.operand, to_pubmed, (AndNode, OrNode, NearNode))
        return f"NOT {inner}"
    if isinstance(node, (AndNode, NearNode)):
        left = _wrap_child(node.left, to_pubmed, (OrNode,))
        right = _wrap_child(node.right, to_pubmed, (OrNode,))
        return f"{left} AND {right}"
    if isinstance(node, OrNode):
        return f"{to_pubmed(node.left)} OR {to_pubmed(node.right)}"
    raise TypeError(f"Unsupported AST node: {type(node)}")


_SCOPUS_FIELDS = {
    "TI": "TITLE",
    "TITLE": "TITLE",
    "AB": "ABS",
    "ABS": "ABS",
    "ABSTRACT": "ABS",
    "TIAB": "TITLE-ABS",
    "TITLE-ABS": "TITLE-ABS",
    "AU": "AUTH",
    "AUTHOR": "AUTH",
    "KW": "KEY",
    "KEY": "KEY",
    "MESH": "KEY",
}


def to_scopus(node: BooleanNode) -> str:
    if isinstance(node, TermNode):
        return _format_term(node.value, node.quoted)
    if isinstance(node, FieldTermNode):
        tag = _SCOPUS_FIELDS.get(node.field.upper(), node.field.upper())
        return f"{tag}({_format_term(node.value, node.quoted)})"
    if isinstance(node, NotNode):
        inner = _wrap_child(node.operand, to_scopus, (AndNode, OrNode, NearNode))
        return f"NOT {inner}"
    if isinstance(node, NearNode):
        left = _wrap_child(node.left, to_scopus, (AndNode, OrNode))
        right = _wrap_child(node.right, to_scopus, (AndNode, OrNode))
        return f"{left} W/{node.distance} {right}"
    if isinstance(node, AndNode):
        left = _wrap_child(node.left, to_scopus, (OrNode,))
        right = _wrap_child(node.right, to_scopus, (OrNode,))
        return f"{left} AND {right}"
    if isinstance(node, OrNode):
        return f"{to_scopus(node.left)} OR {to_scopus(node.right)}"
    raise TypeError(f"Unsupported AST node: {type(node)}")


_WOS_FIELDS = {
    "TI": "TI",
    "TITLE": "TI",
    "AB": "AB",
    "ABS": "AB",
    "ABSTRACT": "AB",
    "TIAB": "TS",
    "TITLE-ABS": "TS",
    "AU": "AU",
    "AUTHOR": "AU",
    "KW": "TS",
    "MESH": "TS",
    "TS": "TS",
}


def to_wos(node: BooleanNode) -> str:
    if isinstance(node, TermNode):
        return _format_term(node.value, node.quoted)
    if isinstance(node, FieldTermNode):
        tag = _WOS_FIELDS.get(node.field.upper(), node.field.upper())
        return f"{tag}=({_format_term(node.value, node.quoted)})"
    if isinstance(node, NotNode):
        inner = _wrap_child(node.operand, to_wos, (AndNode, OrNode, NearNode))
        return f"NOT {inner}"
    if isinstance(node, NearNode):
        left = _wrap_child(node.left, to_wos, (AndNode, OrNode))
        right = _wrap_child(node.right, to_wos, (AndNode, OrNode))
        return f"{left} NEAR/{node.distance} {right}"
    if isinstance(node, AndNode):
        left = _wrap_child(node.left, to_wos, (OrNode,))
        right = _wrap_child(node.right, to_wos, (OrNode,))
        return f"{left} AND {right}"
    if isinstance(node, OrNode):
        return f"{to_wos(node.left)} OR {to_wos(node.right)}"
    raise TypeError(f"Unsupported AST node: {type(node)}")


_EPMC_FIELDS = {
    "TI": "TITLE",
    "TITLE": "TITLE",
    "AB": "ABSTRACT",
    "ABS": "ABSTRACT",
    "ABSTRACT": "ABSTRACT",
    "AU": "AUTH",
    "AUTHOR": "AUTH",
    "KW": "KW",
    "MESH": "MESH",
}


def to_europepmc(node: BooleanNode) -> str:
    if isinstance(node, TermNode):
        return _format_term(node.value, node.quoted)
    if isinstance(node, FieldTermNode):
        formatted = _format_term(node.value, node.quoted)
        upper = node.field.upper()
        if upper in ("TIAB", "TITLE-ABS"):
            return f"(TITLE:{formatted} OR ABSTRACT:{formatted})"
        tag = _EPMC_FIELDS.get(upper, upper)
        return f"{tag}:{formatted}"
    if isinstance(node, NotNode):
        inner = _wrap_child(node.operand, to_europepmc, (AndNode, OrNode, NearNode))
        return f"NOT {inner}"
    if isinstance(node, (AndNode, NearNode)):
        left = _wrap_child(node.left, to_europepmc, (OrNode,))
        right = _wrap_child(node.right, to_europepmc, (OrNode,))
        return f"{left} AND {right}"
    if isinstance(node, OrNode):
        return f"{to_europepmc(node.left)} OR {to_europepmc(node.right)}"
    raise TypeError(f"Unsupported AST node: {type(node)}")


_CT_FIELDS = {
    "TI": "AREA[BriefTitle]",
    "TITLE": "AREA[BriefTitle]",
    "AB": "AREA[BriefSummary]",
    "ABS": "AREA[BriefSummary]",
    "ABSTRACT": "AREA[BriefSummary]",
    "AU": "AREA[OverallOfficialName]",
    "AUTHOR": "AREA[OverallOfficialName]",
    "MESH": "AREA[ConditionMeshTerm]",
}


def to_clinicaltrials(node: BooleanNode) -> str:
    if isinstance(node, TermNode):
        return _format_term(node.value, node.quoted)
    if isinstance(node, FieldTermNode):
        formatted = _format_term(node.value, node.quoted)
        prefix = _CT_FIELDS.get(node.field.upper(), "")
        return f"{prefix}{formatted}" if prefix else formatted
    if isinstance(node, NotNode):
        inner = _wrap_child(node.operand, to_clinicaltrials, (AndNode, OrNode, NearNode))
        return f"NOT {inner}"
    if isinstance(node, (AndNode, NearNode)):
        left = _wrap_child(node.left, to_clinicaltrials, (OrNode,))
        right = _wrap_child(node.right, to_clinicaltrials, (OrNode,))
        return f"{left} AND {right}"
    if isinstance(node, OrNode):
        return f"{to_clinicaltrials(node.left)} OR {to_clinicaltrials(node.right)}"
    raise TypeError(f"Unsupported AST node: {type(node)}")
