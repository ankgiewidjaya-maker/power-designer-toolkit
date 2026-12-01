import csv
import io

def rows_to_csv(rows):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Parameter", "Value"])
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")
