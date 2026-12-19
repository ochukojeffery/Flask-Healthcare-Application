# User Income & Expense App (Flask + MongoDB + Jupyter)

## Project structure
```
flask_user_data_app/
├── app.py            Flask app: form, saves to MongoDB, /export, /health
├── user.py           "User" class (validation + data processing)
├── db.py             MongoDB connection
├── export_csv.py     Loops through MongoDB records -> data/users.csv
├── seed_data.py      OPTIONAL: 80 fake users for testing the notebook
├── analysis.ipynb    Load CSV, make + export charts
├── requirements.txt
├── .env.example      copy to .env
├── templates/        index.html, success.html
├── deploy/           userapp.service, nginx_userapp.conf (AWS)
├── data/             users.csv is written here
└── charts/           exported PNG charts
```

## 1. Local setup
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # Windows: copy .env.example .env
```

## 2. MongoDB
Option A (local): install MongoDB Community Server, make sure it is running, keep `MONGO_URI=mongodb://localhost:27017`.
Option B (cloud, also used on AWS): MongoDB Atlas free M0 cluster -> Database Access (create user) -> Network Access (add your IP) -> Connect -> Drivers -> paste the connection string into `MONGO_URI` in `.env`.

## 3. Run and function-test the web app
```bash
python app.py
```
Open http://127.0.0.1:5000

Test cases:
| # | Action | Expected |
|---|--------|----------|
| 1 | Fill Age 30, Gender Female, Income 200000, tick Utilities (15000) and Shopping (30000), Submit | Redirect to "Thank you" page |
| 2 | Untick a category | Its amount box is disabled and ignored |
| 3 | Submit with Age 0 or empty gender | Rejected (browser or server error message) |
| 4 | Open MongoDB Compass (or `mongosh`) -> `user_data_db.users` | Your records appear, with an `expenses` sub-document |
| 5 | Visit http://127.0.0.1:5000/health | `ok` |

Check data from the terminal:
```bash
mongosh
use user_data_db
db.users.find().pretty()
```

## 4. Export to CSV
```bash
python export_csv.py       # or visit http://127.0.0.1:5000/export
```
Creates `data/users.csv`. No real data yet? `python seed_data.py` first, then export.

## 5. Jupyter analysis
```bash
jupyter notebook analysis.ipynb
```
Run all cells (Kernel -> Restart & Run All). Charts are saved in `charts/` (200 dpi PNG) for your PowerPoint.

## 6. Host on AWS (EC2 + Gunicorn + Nginx)
1. EC2 -> Launch instance -> Ubuntu 22.04, t2/t3.micro, create key pair (.pem).
2. Security group inbound: SSH 22 (My IP), HTTP 80 (Anywhere).
3. Use MongoDB Atlas; add the EC2 public IP in Atlas Network Access.
4. `ssh -i yourkey.pem ubuntu@<EC2-PUBLIC-IP>`
5. `sudo apt update && sudo apt install -y python3-venv python3-pip nginx`
6. From your computer: `scp -i yourkey.pem -r flask_user_data_app ubuntu@<EC2-PUBLIC-IP>:/home/ubuntu/`
7. On the server:
   ```bash
   cd ~/flask_user_data_app
   python3 -m venv venv && source venv/bin/activate
   pip install Flask pymongo gunicorn python-dotenv
   cp .env.example .env && nano .env     # set MONGO_URI (Atlas) and SECRET_KEY
   ```
8. Run as a service:
   ```bash
   sudo cp deploy/userapp.service /etc/systemd/system/
   sudo systemctl daemon-reload && sudo systemctl enable --now userapp
   sudo systemctl status userapp
   ```
9. Nginx:
   ```bash
   sudo cp deploy/nginx_userapp.conf /etc/nginx/sites-available/userapp
   sudo ln -s /etc/nginx/sites-available/userapp /etc/nginx/sites-enabled/
   sudo rm /etc/nginx/sites-enabled/default
   sudo nginx -t && sudo systemctl restart nginx
   ```
10. Open `http://<EC2-PUBLIC-IP>`. Logs: `sudo journalctl -u userapp -n 50`.

Optional: Elastic IP (fixed address) and Certbot HTTPS if you own a domain.
