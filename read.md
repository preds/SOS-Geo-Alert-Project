python manage.py runserver

python manage.py runserver 192.168.11.192:80


    tree -I 'venv' -a


Get-ChildItem -Recurse -Directory | Where-Object { $_.Name -ne '.venv' }
