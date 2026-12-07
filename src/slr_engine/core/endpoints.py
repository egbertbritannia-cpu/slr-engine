"""Endpoint configuration for normal operation and explicitly isolated runs."""

import os
from urllib.parse import urlsplit


def offline_testing() -> bool:
    return os.environ.get("SLR_OFFLINE_TEST") == "1"


def _base(name: str, default: str, *, local_only: bool = False) -> str:
    value = os.environ.get(name, "").strip()
    if offline_testing() and not value:
        raise RuntimeError(f"Chế độ offline yêu cầu cấu hình {name} tới dịch vụ giả lập.")
    value = value or default
    parsed = urlsplit(value)
    if parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.path not in ("", "/"):
        raise ValueError(f"{name} phải là URL gốc không chứa thông tin xác thực.")
    try:
        port = parsed.port
    except ValueError as exc:
        raise ValueError(f"Cổng {name} không hợp lệ.") from exc
    if local_only or offline_testing():
        if parsed.scheme != "http" or parsed.hostname != "127.0.0.1" or not port:
            raise ValueError(f"{name} phải trỏ tới cổng giả lập trên 127.0.0.1.")
        if offline_testing() and port == 11434:
            raise ValueError("Không được dùng cổng Ollama thật khi chạy offline.")
    elif parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError(f"{name} không hợp lệ.")
    return value.rstrip("/")


def ollama_base() -> str:
    return _base("SLR_OLLAMA_BASE_URL", "http://127.0.0.1:11434", local_only=True)


def openalex_base() -> str:
    if offline_testing():
        return _base("SLR_OPENALEX_BASE_URL", "https://api.openalex.org", local_only=True)
    configured = os.environ.get("SLR_OPENALEX_BASE_URL", "").strip().rstrip("/")
    if configured and configured != "https://api.openalex.org":
        raise ValueError("Ngoài chế độ offline, OpenAlex phải dùng endpoint chính thức HTTPS.")
    return "https://api.openalex.org"


def semantic_scholar_base() -> str:
    if offline_testing():
        return _base("SLR_SEMANTIC_SCHOLAR_BASE_URL", "https://api.semanticscholar.org", local_only=True)
    configured = os.environ.get("SLR_SEMANTIC_SCHOLAR_BASE_URL", "").strip().rstrip("/")
    if configured and configured != "https://api.semanticscholar.org":
        raise ValueError("Ngoài chế độ offline, Semantic Scholar phải dùng endpoint chính thức HTTPS.")
    return "https://api.semanticscholar.org"


def unpaywall_base() -> str:
    if offline_testing():
        return _base("SLR_UNPAYWALL_BASE_URL", "https://api.unpaywall.org", local_only=True)
    configured = os.environ.get("SLR_UNPAYWALL_BASE_URL", "").strip().rstrip("/")
    if configured and configured != "https://api.unpaywall.org":
        raise ValueError("Ngoài chế độ offline, Unpaywall phải dùng endpoint chính thức HTTPS.")
    return "https://api.unpaywall.org"


def pubmed_base() -> str:
    if offline_testing():
        return _base("SLR_PUBMED_BASE_URL", "https://eutils.ncbi.nlm.nih.gov", local_only=True)
    configured = os.environ.get("SLR_PUBMED_BASE_URL", "").strip().rstrip("/")
    if configured and configured != "https://eutils.ncbi.nlm.nih.gov":
        raise ValueError("Ngoài chế độ offline, PubMed phải dùng endpoint chính thức HTTPS.")
    return "https://eutils.ncbi.nlm.nih.gov"


def europepmc_base() -> str:
    if offline_testing():
        return _base("SLR_EUROPEPMC_BASE_URL", "https://www.ebi.ac.uk", local_only=True)
    configured = os.environ.get("SLR_EUROPEPMC_BASE_URL", "").strip().rstrip("/")
    if configured and configured != "https://www.ebi.ac.uk":
        raise ValueError("Ngoài chế độ offline, EuropePMC phải dùng endpoint chính thức HTTPS.")
    return "https://www.ebi.ac.uk"


def clinicaltrials_base() -> str:
    if offline_testing():
        return _base("SLR_CLINICALTRIALS_BASE_URL", "https://clinicaltrials.gov", local_only=True)
    configured = os.environ.get("SLR_CLINICALTRIALS_BASE_URL", "").strip().rstrip("/")
    if configured and configured != "https://clinicaltrials.gov":
        raise ValueError("Ngoài chế độ offline, ClinicalTrials.gov phải dùng endpoint chính thức HTTPS.")
    return "https://clinicaltrials.gov"
