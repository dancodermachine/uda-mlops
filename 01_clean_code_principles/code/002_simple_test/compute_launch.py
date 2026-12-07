def days_until_launch(current_day: int, launch_day: int) -> int:
    """
    Compute the number of days left before launch.

    Parameters
    ----------
    current_day : int
        Current day, as an integer day number.
    launch_day : int
        Launch day, as an integer day number.

    Returns
    -------
    int
        Days remaining until launch, computed as ``launch_day - current_day``.
        Negative if the launch day has already passed.
    """
    return launch_day - current_day
