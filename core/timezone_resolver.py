"""Deterministic timezone resolver for Phase 23E.

Implements the three-level resolver chain:
  project.timezone → user.timezone → org.default_timezone → "UTC"

Design constraints:
  - Pure Python. No database imports. No I/O.
  - All arguments optional — partial chains are valid (e.g. no project context).
  - Uses getattr() with None default — safe against ORM objects and mock objects.
  - Returns a non-empty IANA timezone string in all code paths.
"""


def resolve_timezone(project=None, user=None, org=None) -> str:
    """Resolve the display timezone for a request context.

    Priority order (first non-empty value wins):
      1. project.timezone  — shoot-specific override
      2. user.timezone     — personal preference
      3. org.default_timezone — org-wide setting
      4. "UTC"             — safe final fallback

    Args:
        project: ORM CallSheet (or any object with .timezone attribute), or None.
        user:    ORM User (or any object with .timezone attribute), or None.
        org:     ORM Organization (or any object with .default_timezone attribute), or None.

    Returns:
        IANA timezone string, e.g. "Europe/Berlin". Never empty, never None.
    """
    if project is not None:
        tz = getattr(project, "timezone", None)
        if tz:
            return tz

    if user is not None:
        tz = getattr(user, "timezone", None)
        if tz:
            return tz

    if org is not None:
        tz = getattr(org, "default_timezone", None)
        if tz:
            return tz

    return "UTC"
