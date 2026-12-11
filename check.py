import sqlite3
db = sqlite3.connect("words.db")

print("POS codes:")
for r in db.execute("SELECT pos, COUNT(*) FROM synsets GROUP BY pos ORDER BY 2 DESC"):
    print(" ", r)

print("\nSynonyms of 'su':")
for r in db.execute("""
    SELECT s.definition, o.word
    FROM senses w
    JOIN synsets s ON s.id = w.synset_id
    JOIN senses o ON o.synset_id = w.synset_id AND o.word != w.word
    WHERE w.word_key = 'su'"""):
    print(" ", r)

print("\nWords that have at least one synonym:")
print(" ", db.execute("""
    SELECT COUNT(DISTINCT w.word_key) FROM senses w
    JOIN senses o ON o.synset_id = w.synset_id AND o.word != w.word""").fetchone()[0])

for code in ("r", "c", "p"):
    print(code, db.execute("""SELECT w.word, s.definition FROM senses w
        JOIN synsets s ON s.id = w.synset_id
        WHERE s.pos = ? LIMIT 4""", (code,)).fetchall())