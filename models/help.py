class Help:
    def __init__(self, command_name: str, usage: str, description: str):
        self.command_name = command_name
        self.usage = usage
        self.description = description

    def __str__(self):
        return f"  {self.command_name:<20} {self.usage:<30} {self.description}"
