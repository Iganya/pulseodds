import requests
from bs4 import BeautifulSoup

URL = "https://quotes.toscrape.com/login"

session = requests.Session()             # keeps cookies between requests

page = session.get(URL, timeout=10)
page.raise_for_status()
soup = BeautifulSoup(page.text, "html.parser")
token = soup.select_one("input[name=csrf_token]")["value"]

form = {"csrf_token": token, "username": "test", "password": "test"}
result = session.post(URL, data=form, timeout=10)
result.raise_for_status()

if "Logout" in result.text:
    print("Login worked")
else:
    print("Login failed")