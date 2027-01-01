mysql -u Di4nce -p risikoregister < sporringer.sql

sudo apt install python3-venv
python3 -m venv venv
source venv/bin/activate
pip install flask mysql-connector-python

echo "venv/" >> .gitignore

mysql -u Di4nce -p risikoregister
