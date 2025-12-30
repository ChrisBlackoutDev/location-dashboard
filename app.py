import os
import numpy as np
import matplotlib.pyplot as plt
from flask import Flask, render_template, Response
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from io import BytesIO
from matplotlib import rcParams
from matplotlib import font_manager as fm

app = Flask(__name__)

'''
# Google Sheets API setup
json_key_file = "EXAMPLE.json"  # Make sure this file is in the same directory
SHEET_NAME = "EXAMPLE_SHEET"
TAB_NAME = "EXAMPLE_TAB"
COLUMN_KEY = "EXAMPLE_COLUMN"
COLUMN_VALUE = "EXAMPLE_VALUE"

script_dir = os.path.dirname(os.path.abspath(__file__))
SERVICE_ACCOUNT_FILE = os.path.join(script_dir, json_key_file)

# Set up Google Sheets API authentication
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name(SERVICE_ACCOUNT_FILE, scope)
client = gspread.authorize(creds)
'''


'''
def get_latest_data():
    """Fetches the latest data from Google Sheets and processes it, ensuring all valid rows are included."""

    worksheet = client.open(SHEET_NAME).worksheet(TAB_NAME)

    # Get all rows from the sheet
    all_rows = worksheet.get_all_values()  # Fetches all rows as a list of lists
    headers = all_rows[0]  # First row contains headers
    data_rows = all_rows[1:]  # Skip headers

    # Find the indexes of the target columns
    try:
        key_col_index = headers.index(COLUMN_KEY)  # Zero-based index
        value_col_index = headers.index(COLUMN_VALUE)
        address_col_index = 1  # Column B corresponds to index 1 (zero-based index)
    except ValueError as e:
        raise Exception(f"One of the columns was not found in the sheet: {e}")

    # Ensure we process only rows where Column A (first column) is filled
    data_list = []
    for row in data_rows:
        if row[0].strip():  # Check if Column A is filled
            key = row[key_col_index].strip() if key_col_index < len(row) else "EXAMPLE_DEFAULT"
            value = row[value_col_index].strip() if value_col_index < len(row) else "EXAMPLE_VALUE"
            address = row[address_col_index].strip() if address_col_index < len(row) else "EXAMPLE_ADDRESS"

            if not key:
                key = "EXAMPLE_DEFAULT"
            if not value:
                value = "EXAMPLE_VALUE"
            if not address:
                address = "EXAMPLE_ADDRESS"

            data_list.append([key, value, address])  # Now includes address as the third element
    
    return(data_list)
'''

def get_latest_data():
    """Returns mock data for demo purposes."""
    # Mock rows: [location, location_status, address/source]
    # Adjust these to simulate real data; aim for 10-50 rows for a nice chart.
    data_list = [
        ["first location", "Location", "123 Main St"],
        ["first location", "Location", "456 Elm St"],
        ["first location", "No Data", "789 Oak St"],
        ["second location", "Location", "101 Pine St"],
        ["second location", "No Data", "202 Birch St"],
        ["second location", "Location", "303 Cedar St"],
        ["third location", "No Data", "404 Maple St"],
        ["third location", "Location", "505 Walnut St"],
        ["first location", "Location", "606 Chestnut St"],
        ["second location", "No Data", "707 Spruce St"],
        # Add more rows as needed for variety
    ]
    return data_list

def make_chart(data_list):
    """Generates a dynamic polar chart with adjusted figure size and legend placement."""

    # Load custom font
    script_dir = os.path.dirname(os.path.abspath(__file__))
    font_path = os.path.join(script_dir, "Montserrat/static/Montserrat-Regular.ttf")
    prop = fm.FontProperties(fname=font_path)
    rcParams['font.family'] = prop.get_name()

    # Extract locations, location statuses, and sources
    locations = [row[0] for row in data_list]
    location_statuses = [row[1] for row in data_list]
    sources = [row[2] for row in data_list]

    # Count occurrences
    location_counts = {loc: locations.count(loc) for loc in set(locations)}
    location_status_counts = {loc: {} for loc in set(locations)}
    source_counts = {loc: {} for loc in set(locations)}

    for loc, status, source in zip(locations, location_statuses, sources):
        location_status_counts[loc][status] = location_status_counts[loc].get(status, 0) + 1
        source_counts[loc][source] = source_counts[loc].get(source, 0) + 1
            
    # Prepare data for plotting
    outer_labels = list(location_counts.keys())
    outer_sizes = np.array([location_counts[label] for label in outer_labels])

    unique_statuses = sorted(set(location_statuses))
    unique_sources = sorted(set(sources))

    inner_sizes = np.zeros((len(outer_labels), len(unique_statuses)))
    third_ring_sizes = np.zeros((len(outer_labels), len(unique_sources)))

    for i, loc in enumerate(outer_labels):
        for j, status in enumerate(unique_statuses):
            inner_sizes[i, j] = location_status_counts[loc].get(status, 0)
        for k, source in enumerate(unique_sources):
            third_ring_sizes[i, k] = source_counts[loc].get(source, 0)

    # Normalize values for polar chart
    vals_norm = inner_sizes / inner_sizes.sum() * 2 * np.pi
    vals_left = np.cumsum(np.append(0, vals_norm.flatten()[:-1])).reshape(inner_sizes.shape)

    third_vals_norm = third_ring_sizes / third_ring_sizes.sum() * 2 * np.pi
    third_vals_left = np.cumsum(np.append(0, third_vals_norm.flatten()[:-1])).reshape(third_ring_sizes.shape)

    # Colormaps
    cmap_outer = plt.colormaps["Set3"]
    cmap_inner = plt.colormaps["Paired"]
    cmap_third = plt.colormaps["tab20"]

    outer_colors = cmap_outer(np.linspace(0, 1, len(outer_labels)))
    inner_colors = cmap_inner(np.linspace(0, 1, len(unique_statuses)))
    third_colors = cmap_third(np.linspace(0, 1, len(unique_sources)))

    # **Increase figure size**
    fig, ax = plt.subplots(figsize=(10, 10), subplot_kw={'projection': 'polar'})  # Bigger figure

    size = 0.2  # Thickness of the rings

    # Draw outer ring
    ax.bar(x=vals_left[:, 0], width=vals_norm.sum(axis=1), bottom=1-size, height=size,
            color=outer_colors, edgecolor='w', linewidth=1, align="edge")

    # Draw inner ring
    ax.bar(x=vals_left.flatten(), width=vals_norm.flatten(), bottom=1-2*size, height=size,
            color=inner_colors, edgecolor='w', linewidth=1, align="edge")

    # Draw third ring
    ax.bar(x=third_vals_left.flatten(), width=third_vals_norm.flatten(), bottom=1-3*size, height=size,
            color=third_colors, edgecolor='w', linewidth=1, align="edge")

    # Position labels dynamically
    outer_positions = vals_left[:, 0] + vals_norm.sum(axis=1) / 2
    for i, label in enumerate(outer_labels):
        ax.text(outer_positions[i], 1.1, label, ha='center', va='center', fontsize=12, color='black', fontweight='bold')

    # Add value labels to each section of the rings
    for i, loc in enumerate(outer_labels):
        # Outer ring labels
        ax.text(outer_positions[i], 1 - size / 2, str(outer_sizes[i]), ha='center', va='center', fontsize=10, color='black')

        # Inner ring labels
        for j, status in enumerate(unique_statuses):
            angle = vals_left[i, j] + vals_norm[i, j] / 2
            value = int(inner_sizes[i, j])
            if value > 0:
                ax.text(angle, 1 - 1.5 * size, str(value), ha='center', va='center', fontsize=8, color='black')

        # Third ring labels
        for k, source in enumerate(unique_sources):
            angle = third_vals_left[i, k] + third_vals_norm[i, k] / 2
            value = int(third_ring_sizes[i, k])
            if value > 0:
                ax.text(angle, 1 - 2.5 * size, str(value), ha='center', va='center', fontsize=8, color='black')

    # **Adjust legend position**
    legend_patches_status = [plt.Line2D([0], [0], color=inner_colors[i], lw=4) for i in range(len(unique_statuses))]
    legend_patches_sources = [plt.Line2D([0], [0], color=third_colors[i], lw=4) for i in range(len(unique_sources))]

    ax.legend(legend_patches_status + legend_patches_sources, unique_statuses + unique_sources, 
              loc='upper left', bbox_to_anchor=(1.2, 1), title="Location Status & Sources", fontsize=10)

    ax.set(title="Location by Region")
    ax.set_axis_off()

    # Save as image
    img = BytesIO()
    plt.savefig(img, format="png", bbox_inches="tight", dpi=500)
    img.seek(0)
    plt.close(fig)
    return img

@app.route('/')
def index():
    """Renders the homepage."""
    total_users = len(get_latest_data())
    return render_template("index.html", total_users=total_users)


@app.route('/chart')
def chart():
    """Serves the dynamically generated chart."""
    img = make_chart(get_latest_data())
    return Response(img.getvalue(), mimetype='image/png')


if __name__ == '__main__':
    app.run(debug=True)
