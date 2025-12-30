# Location Dashboard

This Flask-based web application visualizes location data using a multi-ring polar chart generated with Matplotlib. It displays data breakdowns by region (outer ring), status (middle ring), and sources/addresses (inner ring), along with a total entry count. Originally integrated with Google Sheets for real-time data during an internship, the code now uses mock data with sensitive elements removed.

## Demo
Screenshot of the dashboard with mock data:

![Demo Screenshot](demo.png)

(Total entries: 10 in the example.)

## Setup
1. Clone the repository:
   ```
   git clone https://github.com/yourusername/location-dashboard.git
   ```

2. Create and activate a virtual environment (Python 3.12+):
   ```
   python -m venv venv
   ```
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

4. (Optional) For custom Montserrat font: Download `Montserrat-Regular.ttf` from Google Fonts and place in `Montserrat/static/`.

5. Run the app:
   ```
   python app.py
   ```
   Access at http://127.0.0.1:5000/.

## Customization
- Edit mock data in `get_latest_data()` in `app.py`.
- To enable Google Sheets: Uncomment relevant code, provide a service account JSON (not committed), and update variables. Share the sheet with the account's email.

## Dependencies
- Flask
- NumPy, Matplotlib
- gspread, oauth2client (for Sheets integration, if enabled)

See `requirements.txt` for details.

## Notes
- Runs in debug mode; use a production server like Gunicorn for deployment.
- Compatible with Python 3.8+.
- Chart may fallback to default fonts if custom font is missing.

## License
MIT License—see LICENSE file.
