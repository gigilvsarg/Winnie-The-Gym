def csv_list(value):
    """Parse a comma separated environment variable into a list of strings."""
    return [item.strip() for item in value.split(',') if item.strip()]
