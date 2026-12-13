"""Explicit tab suspension eligibility; never a hard CPU/RAM cap."""
def can_freeze(*, active, private, mail, audible, loading):
    return not any((active,private,mail,audible,loading))
