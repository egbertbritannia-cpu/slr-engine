"""User-facing locator helpers; refine as scenarios are authored."""


def button(page, name):
    return page.get_by_role("button", name=name, exact=True)
