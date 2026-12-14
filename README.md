# BloodBridge – Blood Bank Management System

A responsive Flask website prototype based on the project topic: **Optimizing Blood Resources Using AWS EC2, DynamoDB, and IAM Integration**.

## Included features
- Email/password registration and login
- Password hashing and session-based login
- Dashboard with donor, request and inventory summaries
- Donor account directory
- Blood request form and request list
- Blood inventory screen
- Administrator-only inventory editing
- Responsive layout for mobile and desktop

## Run on your computer

1. Install Python 3.10 or newer.
2. Extract this ZIP and open a terminal in the `BloodBridge` folder.
3. Create a virtual environment (recommended):

   Windows:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

   macOS/Linux:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Start the website:
   ```bash
   python app.py
   ```
6. Open `http://127.0.0.1:5000` in your browser.
7. Select **Create an account**, register with your email and password, then log in.

## AWS architecture for the next development phase

This ZIP is a working local prototype. It uses SQLite locally so it can run without an AWS account.

For the cloud deployment described in the project title, the intended architecture is:

- **Amazon EC2:** host the Flask application.
- **Amazon DynamoDB:** store user profiles, blood requests and inventory records.
- **AWS IAM role:** grant the EC2 application only the DynamoDB permissions it needs. Do not place AWS access keys in source code.
- **Nginx + HTTPS:** reverse proxy and secure browser traffic using a TLS certificate.
- **Notifications:** add an approved email/SMS provider or AWS messaging service in a later phase.

Before public deployment, replace the local SQLite data layer with DynamoDB, configure a production secret key, disable Flask debug mode, add CSRF protection, input validation, rate limiting, backups and HTTPS.

## Important project limitation

This is an educational demonstration, not a live blood bank or medical service. Inventory figures are sample data; donor details and blood requests are not verified, and the website does not contact hospitals or send real emergency notifications. Never use demo stock figures to make medical decisions.
