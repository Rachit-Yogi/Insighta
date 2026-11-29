def format_timestamp(seconds: float):

    minutes = int(seconds // 60)
    remaining_seconds = int(seconds % 60)

    return f"{minutes}:{remaining_seconds:02d}"
