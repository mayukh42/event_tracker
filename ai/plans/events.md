
# Event Tracker

A simple python flask app created with 

- Strata (Arch Linux)
- Mistral 5 Nano 95B/ 40GB
- RTX 3060 12GB
- i7 12700KF
- 48GB DDR4 (60GB total RAM + VRAM)

## Project Structure

```
event_tracker/
├── app.py
├── schema.sql
├── requirements.txt
├── templates/
│   ├── base.html
│   ├── event_edit.html
│   └── event_list.html
└── static/
    └── styles.css
```

### git init

```
# 1. Connect your local repo to the new remote
git remote add origin <repository-URL>

# 2. Fetch the newly created remote main branch
git fetch origin

# 3. Rebase your feature commits onto remote main
git rebase origin/main --allow-unrelated-histories

# 4. Push your feature branch up
git push -u origin feature
```

### encrypt db file and store elsewhere

#### age

```
# Encrypt database into a safe file
age -p data/app.db > app.db.age

# Decrypt database into a safe file
mkdir -p data
age -d app.db.age > data/app.db

```

#### openssl

```
# Encrypt
openssl enc -aes-256-cbc -pbkdf2 -salt -in data/app.db -out app.db.enc

# Decrypt
openssl enc -d -aes-256-cbc -pbkdf2 -in app.db.enc -out data/app.db
```

#### gpg

```
# Encrypt
gpg -c --cipher-algo AES256 -o app.db.gpg data/app.db

# Decrypt
gpg -d -o data/app.db app.db.gpg

```

## Run the application

```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py

```

## Run tests

```
python -m unittest discover -s tests -v
```

## Check outbound connectivity on container

### TCP check 

As curl, wget, nc, nslookup, or even ping are not installed in the container, use bash's inbuilt /dev/tcp to open a tcp connection to host/port:

```
# open terminal to container
docker exec -it  strata bash

# run the tcp check
timeout 3 bash -c "< /dev/tcp/1.1.1.1/443" && echo "IP Online" || echo "IP Offline"
```

It should give the below output

```
bash: connect: Network is unreachable
bash: line 1: /dev/tcp/1.1.1.1/443: Network is unreachable
IP Offline
```

### Domain check (untested, redundant as TCP check supercedes it)

```
timeout 3 bash -c "</dev/tcp/https://google.com" && echo "DNS & Web Online" || echo "Failed"
```

## Prompts

### 1

```
create a python flask app that captures generic events:
1. an edit view - event name, type (one of game, dev, tv, misc), timestamp (default current_timestamp), duration (float), and remarks. events are in a sqlite db
2. a list view showing past events with an edit button per row that goes back to edit view, and sort buttons asc/ desc for type, timestamp, and duration fields

the flask app should follow standard project structure, keep html files in template and stylesheets in static/styles.css

```

### 2

```
modify styles.css to capture colors in their own variables put them at the top then reuse throughout the file
```

### 3

```
when editing an event, only allow changing name, duration, and description. everything else should be readonly once created
```

### 4

```
create a Dockerfile and docker-compose.yml for the app
```

### 5

```
create a .gitignore for py project
```

### 6

```
in /projects/app.py, refactor code to separate handler functions into their own files
```

### 7

```
continue
```

### 8

```
add a home page, which has a banner in large font - "Events Tracker". in the middle of pacge it should have a pie chart that shows how the different event types, i.e. 'game', 'dev', 'tv', 'misc', are distributed across all records in the table
```

### 9

```
create a README.md that captures basic major functionality of the app
```

### 10

```
when editing an event, only allow changing name, duration, and description. everything else should be readonly once created (repeat, prompt test)
```
