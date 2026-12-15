# ctf_target.py -- a DELIBERATELY vulnerable login. Run it ONLY on your own machine.
import sqlite3
import uvicorn
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse

# A throwaway in-memory database with two users, each hiding a secret flag.
# check_same_thread=False lets FastAPI's worker threads share this one connection;
# we only ever read from it, so that is safe here.
db = sqlite3.connect(':memory:', check_same_thread=False)
db.execute('CREATE TABLE users (username TEXT, password TEXT, flag TEXT)')
db.executemany('INSERT INTO users VALUES (?, ?, ?)', [
    ('bob',   'S6p!nwQ2zx8L', 'CTF{single_quotes_are_a_skeleton_key}'),
    ('admin', 'k9$Rf7vT1mAe', 'CTF{a_dash_dash_walked_past_the_password}'),
])
db.commit()

app = FastAPI()

FORM = '''
<h2>CS40 CTF login</h2>
<form method="post">
  <input name="username" placeholder="username">
  <input name="password" placeholder="password" type="password">
  <button>Log in</button>
</form>
'''

@app.get('/', response_class=HTMLResponse)
async def form():
    return FORM

@app.post('/', response_class=HTMLResponse)
async def login(username: str = Form(''), password: str = Form('')):
    # Bound parameters: SQLite treats username and password as data, not SQL.
    row = db.execute(
        "SELECT username, flag FROM users WHERE username=? AND password=?",
        (username, password),
    ).fetchone()
    if row:
        return FORM + f'<p>Logged in as <b>{row[0]}</b>. Flag: <code>{row[1]}</code></p>'
    return FORM + '<p>Wrong username or password.</p>'

if __name__ == '__main__':
    uvicorn.run(app, host='127.0.0.1', port=8000)
