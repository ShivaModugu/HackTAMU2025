from app import app, db


LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
db_host = str(db.db_config.get("host") or "").lower()
if db_host not in LOCAL_HOSTS:
    raise SystemExit("Local database API requires DB_HOST to be a loopback address.")

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False)
