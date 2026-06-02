# fix_encoding.py

with open('data_backup.json', 'rb') as f:
    content = f.read()

try:
    decoded = content.decode('utf-16')
    print("Was UTF-16, converting...")
except:
    try:
        decoded = content.decode('latin-1')
        print("Was latin-1, converting...")
    except:
        decoded = content.decode('utf-8', errors='ignore')
        print("Forcing UTF-8...")

with open('data_backup_clean.json', 'w', encoding='utf-8') as f:
    f.write(decoded)

print("Saved as data_backup_clean.json ✅")