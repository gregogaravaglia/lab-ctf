# Login investigation

## Password-box attack

Write after each label. For "Input tested," copy exactly what you typed in the password box. For "First flag," copy the whole `CTF{...}` message, including the braces.

Input tested: ' OR '1'='1

Why it worked: The password was glued straight into the SQL string, so the quote closed the password value and `OR '1'='1'` added a condition that is always true. Because `AND` binds tighter than `OR`, the query became `(username='bob' AND password='') OR '1'='1'`, which is true for every row, so the first row (bob) came back.

First flag: CTF{single_quotes_are_a_skeleton_key}

## Admin attack

Paste just the username on the empty line between the triple backticks.

```text
admin' --
```

Why it worked: The quote ends the username value right after `admin`, and `--` turns the rest of the line into a comment, so the ` AND password='...'` part is ignored. The query is just `SELECT username, flag FROM users WHERE username='admin'`, which matches admin without needing the password.

Admin flag: CTF{a_dash_dash_walked_past_the_password}

## Repair

The `login` query now uses bound parameters: `db.execute("SELECT username, flag FROM users WHERE username=? AND password=?", (username, password))`. Each `?` is filled by one value from the tuple, and SQLite keeps those values as data separate from the SQL text. So a password like `' OR '1'='1` is compared as the literal 13-character string, never parsed as SQL, and `admin' --` is matched as a username that literally contains a quote and dashes. Both attacks now just fail to match any row, a lone quote no longer causes a SQL error, and the correct username and password still log in to the right account.
