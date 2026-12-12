"""Write the stock report as plain text."""


def write_report(path, lines):
    with open(path, "w") as out:
        for line in lines:
            out.write(line + "\n")
