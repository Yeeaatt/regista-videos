"""Batch 1: 10 topics x 2 languages. Each scene carries its narration chunk ("say")."""
import json, os

def V(day, fmt, de, en, seed):
    return {"day": day, "format": fmt, "de": de, "en": en, "seed": seed}

TOPICS = []

# 1 — Mbappé 22 in 22 (record breakdown)
TOPICS.append(V(1, "record", {
    "scenes": [
        {"type": "hook", "lines": [{"text": "22 SPIELE", "size": 150}, {"text": "22 TORE", "size": 170, "color": "accent"}],
         "subs": [{"text": "Neuer WM-Rekord", "size": 70, "color": "text", "w": "Black", "at": .4}],
         "say": "Zweiundzwanzig WM-Spiele. Zweiundzwanzig Tore. Ein neuer Rekord."},
        {"type": "title", "pill": "WM-REKORDTORSCHÜTZE", "name": ["KYLIAN", "MBAPPÉ"], "sub": "Frankreich",
         "cards": [["3", "TURNIERE"], ["22", "TORE"], ["22", "SPIELE"]],
         "say": "Kylian Mbappé brauchte dafür nur drei Weltmeisterschaften."},
        {"type": "rows", "title": "SEINE WM-TORE", "rows": [["WM 2018", 4], ["WM 2022", 8], ["WM 2026", 10]], "total_label": "TORE",
         "say": "Vier Tore 2018. Acht Tore 2022. Und zehn bei der WM 2026."},
        {"type": "compare", "pill": "DIE EWIGE BESTENLISTE", "head": "Platz 1.", "bars": [["Mbappé", "FRA", 22], ["Messi", "ARG", 21], ["Klose", "GER", 16]],
         "foot": "Klose und Messi: überholt.",
         "say": "Damit überholte er Messi mit einundzwanzig und Miroslav Klose mit sechzehn Toren."},
        {"type": "cta", "lines": ["WIE VIELE", "NOCH?"], "sub": "WM 2030 kommt.", "button": "SCHREIB'S IN DIE KOMMENTARE", "follow": "Folge für mehr Rekorde",
         "say": "Wie viele Tore schafft er noch? Schreib's in die Kommentare!"}],
    "caption": "22 Spiele, 22 Tore 🤯 Mbappé ist der neue WM-Rekordtorschütze. Wie viele schafft er noch? #mbappe #wm2026 #fußball #rekord #messi #klose",
    "title": "Mbappé: 22 Spiele, 22 Tore – neuer WM-Rekord 🤯 #shorts"
}, {
    "scenes": [
        {"type": "hook", "lines": [{"text": "22 GAMES", "size": 150}, {"text": "22 GOALS", "size": 170, "color": "accent"}],
         "subs": [{"text": "A new World Cup record", "size": 70, "color": "text", "w": "Black", "at": .4}],
         "say": "Twenty-two World Cup games. Twenty-two goals. A brand new record."},
        {"type": "title", "pill": "ALL-TIME WORLD CUP TOP SCORER", "name": ["KYLIAN", "MBAPPÉ"], "sub": "France",
         "cards": [["3", "TOURNAMENTS"], ["22", "GOALS"], ["22", "GAMES"]],
         "say": "Kylian Mbappé needed just three World Cups to get there."},
        {"type": "rows", "title": "HIS WORLD CUP GOALS", "rows": [["2018", 4], ["2022", 8], ["2026", 10]], "total_label": "GOALS",
         "say": "Four goals in 2018. Eight in 2022. And ten at the 2026 World Cup."},
        {"type": "compare", "pill": "ALL-TIME LIST", "head": "Number one.", "bars": [["Mbappé", "FRA", 22], ["Messi", "ARG", 21], ["Klose", "GER", 16]],
         "foot": "Messi and Klose: passed.",
         "say": "That took him past Messi on twenty-one, and Miroslav Klose on sixteen."},
        {"type": "cta", "lines": ["HOW MANY", "MORE?"], "sub": "2030 is coming.", "button": "COMMENT BELOW", "follow": "Follow for more records",
         "say": "How many more will he score? Tell me in the comments!"}],
    "caption": "22 games, 22 goals 🤯 Mbappé is the new all-time World Cup top scorer. How many more? #mbappe #worldcup #football #soccer #records",
    "title": "Mbappé: 22 Games, 22 Goals – New World Cup Record 🤯 #shorts"
}, 11))

# 2 — Top 5 World Cup scorers
TOPICS.append(V(2, "top5", {
    "scenes": [
        {"type": "hook", "lines": [{"text": "DIE TOP 5", "size": 150}, {"text": "WM-TORJÄGER", "size": 130, "color": "accent"}, {"text": "aller Zeiten", "size": 70, "w": "Bold", "color": "grey"}],
         "say": "Die fünf besten Torjäger der WM-Geschichte."},
        {"type": "ranking", "title": "WM-TORE", "items": [[1, "Kylian Mbappé", "Frankreich", 22], [2, "Lionel Messi", "Argentinien", 21], [3, "Miroslav Klose", "Deutschland", 16], [4, "Ronaldo", "Brasilien", 15], [5, "G. Müller / H. Kane", "Deutschland / England", 14]],
         "foot": "Platz 1 nach nur 22 Spielen.",
         "say": "Platz fünf: Gerd Müller und Harry Kane mit vierzehn. Platz vier: Ronaldo mit fünfzehn. Platz drei: Miroslav Klose mit sechzehn. Platz zwei: Messi mit einundzwanzig. Und Platz eins: Mbappé mit zweiundzwanzig."},
        {"type": "cta", "lines": ["WER KNACKT", "MBAPPÉ?"], "button": "SCHREIB'S IN DIE KOMMENTARE", "follow": "Folge für mehr Rekorde",
         "say": "Wer knackt Mbappé? Schreib's in die Kommentare!"}],
    "caption": "Die Top 5 WM-Torjäger aller Zeiten ⚽ Wer knackt Mbappé? #wm #fußball #mbappe #messi #klose #top5",
    "title": "Die 5 besten WM-Torjäger aller Zeiten ⚽ #shorts"
}, {
    "scenes": [
        {"type": "hook", "lines": [{"text": "TOP 5", "size": 170}, {"text": "WORLD CUP", "size": 140, "color": "accent"}, {"text": "scorers of all time", "size": 70, "w": "Bold", "color": "grey"}],
         "say": "The top five scorers in World Cup history."},
        {"type": "ranking", "title": "WORLD CUP GOALS", "items": [[1, "Kylian Mbappé", "France", 22], [2, "Lionel Messi", "Argentina", 21], [3, "Miroslav Klose", "Germany", 16], [4, "Ronaldo", "Brazil", 15], [5, "H. Kane / G. Müller", "England / Germany", 14]],
         "foot": "Number one in just 22 games.",
         "say": "Number five: Harry Kane and Gerd Müller with fourteen. Number four: Ronaldo with fifteen. Number three: Miroslav Klose with sixteen. Number two: Messi with twenty-one. And number one: Mbappé with twenty-two."},
        {"type": "cta", "lines": ["WHO CATCHES", "MBAPPÉ?"], "button": "COMMENT BELOW", "follow": "Follow for more records",
         "say": "Who will catch Mbappé? Tell me in the comments!"}],
    "caption": "Top 5 World Cup scorers of all time ⚽ Who catches Mbappé? #worldcup #football #soccer #mbappe #messi #top5",
    "title": "Top 5 World Cup Scorers of All Time ⚽ #shorts"
}, 12))

# 3 — Quiz: Lamine Yamal
TOPICS.append(V(3, "quiz", {
    "scenes": [
        {"type": "hook", "lines": [{"text": "WER", "size": 210}, {"text": "BIN ICH?", "size": 180, "color": "accent"}],
         "subs": [{"text": "4 Hinweise. Errätst du's?", "size": 56, "at": .3}],
         "say": "Wer bin ich? Vier Hinweise."},
        {"type": "clues", "head": "HINWEIS {n} / 4", "clues": ["Ich bin 2007 geboren.", "Mit 16 traf ich bei der EM.", "Mit 17 wurde ich Europameister.", "Mit 19 wurde ich Weltmeister."],
         "say": "Ich bin zweitausendsieben geboren. Mit sechzehn traf ich bei der EM. Mit siebzehn wurde ich Europameister. Und mit neunzehn Weltmeister. Drei, zwei, eins."},
        {"type": "reveal", "name": ["LAMINE", "YAMAL"], "sub": "Spanien · FC Barcelona", "facts": ["Jüngster Torschütze der EM-Geschichte", "Europameister 2024 · Weltmeister 2026"],
         "say": "Es ist Lamine Yamal! Der jüngste Torschütze der EM-Geschichte."},
        {"type": "cta", "lines": ["HAST DU'S", "GEWUSST?"], "button": "SCHREIB'S IN DIE KOMMENTARE", "follow": "Folge für mehr Quizze",
         "say": "Hast du's erraten? Schreib's in die Kommentare!"}],
    "caption": "Wer bin ich? 🤔 4 Hinweise – errätst du's vor der Auflösung? #quiz #fußball #yamal #barcelona #spanien #wm2026",
    "title": "Wer bin ich? ⚽ Errätst du den Spieler? #shorts"
}, {
    "scenes": [
        {"type": "hook", "lines": [{"text": "WHO", "size": 210}, {"text": "AM I?", "size": 200, "color": "accent"}],
         "subs": [{"text": "4 clues. Can you guess?", "size": 56, "at": .3}],
         "say": "Who am I? Four clues."},
        {"type": "clues", "head": "CLUE {n} / 4", "clues": ["I was born in 2007.", "I scored at the Euros at 16.", "I won the Euros at 17.", "I won the World Cup at 19."],
         "say": "I was born in two thousand seven. I scored at the Euros at sixteen. I won the Euros at seventeen. And the World Cup at nineteen. Three, two, one."},
        {"type": "reveal", "name": ["LAMINE", "YAMAL"], "sub": "Spain · FC Barcelona", "facts": ["Youngest scorer in Euros history", "Euro 2024 · World Cup 2026"],
         "say": "It's Lamine Yamal! The youngest scorer in Euros history."},
        {"type": "cta", "lines": ["DID YOU", "GET IT?"], "button": "COMMENT BELOW", "follow": "Follow for more quizzes",
         "say": "Did you get it? Tell me in the comments!"}],
    "caption": "Who am I? 🤔 4 clues – can you guess before the reveal? #quiz #football #soccer #yamal #barcelona #worldcup",
    "title": "Who Am I? ⚽ Guess the Player #shorts"
}, 13))

# 4 — Did you know: first World Cup final halftime show
TOPICS.append(V(4, "fact", {
    "scenes": [
        {"type": "hook", "lines": [{"text": "WUSSTEST", "size": 150}, {"text": "DU?", "size": 220, "color": "accent"}],
         "subs": [{"text": "WM-Finale 2026: zum ersten Mal", "size": 54, "at": .35}, {"text": "eine Halbzeitshow.", "size": 54, "at": .35}],
         "say": "Wusstest du, dass es beim WM-Finale 2026 zum ersten Mal eine Halbzeitshow gab?"},
        {"type": "bignum", "num": "11", "unit": "MINUTEN", "ring": 11 / 60,
         "lines": [{"text": "Madonna · BTS · Shakira", "size": 62}, {"text": "Justin Bieber · Burna Boy", "size": 62}],
         "say": "Elf Minuten mit Madonna, BTS, Shakira, Justin Bieber und Burna Boy."},
        {"type": "reveal", "name": ["RONALDO &", "RONALDINHO"], "sub": "standen mit Madonna auf der Bühne", "facts": [],
         "say": "Und Ronaldo und Ronaldinho standen mit Madonna auf der Bühne."},
        {"type": "cta", "lines": ["TOP", "ODER FLOP?"], "button": "SCHREIB'S IN DIE KOMMENTARE", "follow": "Folge für mehr Fakten",
         "say": "Top oder Flop? Schreib's in die Kommentare!"}],
    "caption": "Die erste Halbzeitshow in einem WM-Finale 🎤 Madonna, BTS, Shakira, Bieber & Burna Boy. Top oder Flop? #wm2026 #bts #shakira #fußball",
    "title": "Die erste WM-Finale-Halbzeitshow 🎤 #shorts"
}, {
    "scenes": [
        {"type": "hook", "lines": [{"text": "DID YOU", "size": 160}, {"text": "KNOW?", "size": 200, "color": "accent"}],
         "subs": [{"text": "The 2026 final had the first ever", "size": 54, "at": .35}, {"text": "World Cup halftime show.", "size": 54, "at": .35}],
         "say": "Did you know the 2026 World Cup final had the first halftime show ever?"},
        {"type": "bignum", "num": "11", "unit": "MINUTES", "ring": 11 / 60,
         "lines": [{"text": "Madonna · BTS · Shakira", "size": 62}, {"text": "Justin Bieber · Burna Boy", "size": 62}],
         "say": "Eleven minutes of Madonna, BTS, Shakira, Justin Bieber and Burna Boy."},
        {"type": "reveal", "name": ["RONALDO &", "RONALDINHO"], "sub": "joined Madonna on stage", "facts": [],
         "say": "And Ronaldo and Ronaldinho joined Madonna on stage."},
        {"type": "cta", "lines": ["HIT", "OR MISS?"], "button": "COMMENT BELOW", "follow": "Follow for more facts",
         "say": "Hit or miss? Tell me in the comments!"}],
    "caption": "The first ever World Cup final halftime show 🎤 Madonna, BTS, Shakira, Bieber & Burna Boy. Hit or miss? #worldcup #bts #shakira #football",
    "title": "The First Ever World Cup Final Halftime Show 🎤 #shorts"
}, 14))

# 5 — Story: 2026 final
TOPICS.append(V(5, "story", {
    "scenes": [
        {"type": "hook", "lines": [{"text": "WM-FINALE", "size": 150}, {"text": "2026", "size": 220, "color": "accent"}],
         "subs": [{"text": "Spanien gegen Argentinien", "size": 60, "at": .3}],
         "say": "WM-Finale 2026. Spanien gegen Argentinien."},
        {"type": "timeline", "head": "DAS FINALE", "teams": ["ESP", "ARG"], "start": "0 : 0",
         "events": [["90'", "Kein Tor nach 90 Minuten", None, "grey"], ["93'", "Rot für Enzo Fernández", None, "accent2"], ["106'", "Ferran Torres trifft!", "1 : 0", "accent"]],
         "say": "Neunzig Minuten lang kein Tor. In der dreiundneunzigsten Minute sieht Enzo Fernández Rot. Dann, in der hundertsechsten Minute: Ferran Torres!"},
        {"type": "bignum", "num": "20:0", "unit": "SCHÜSSE", "ring": 1.0, "lines": [{"text": "bis zum Siegtor", "size": 60, "color": "grey", "w": "Bold"}],
         "say": "Bis zum Siegtor stand es bei den Schüssen zwanzig zu null."},
        {"type": "reveal", "name": ["SPANIEN", "WELTMEISTER"], "sub": "Zum zweiten Mal nach 2010", "facts": [],
         "say": "Spanien ist zum zweiten Mal Weltmeister."},
        {"type": "cta", "lines": ["VERDIENT?"], "button": "SCHREIB'S IN DIE KOMMENTARE", "follow": "Folge für mehr Geschichten",
         "say": "Verdient? Schreib's in die Kommentare!"}],
    "caption": "WM-Finale 2026: 20:0 Schüsse, Rote Karte, Siegtor in der 106. Minute 🏆 Verdient? #wm2026 #spanien #argentinien #messi #fußball",
    "title": "WM-Finale 2026 in 30 Sekunden 🏆 #shorts"
}, {
    "scenes": [
        {"type": "hook", "lines": [{"text": "WORLD CUP", "size": 150}, {"text": "FINAL 2026", "size": 160, "color": "accent"}],
         "subs": [{"text": "Spain vs Argentina", "size": 60, "at": .3}],
         "say": "The 2026 World Cup final. Spain against Argentina."},
        {"type": "timeline", "head": "THE FINAL", "teams": ["ESP", "ARG"], "start": "0 : 0",
         "events": [["90'", "No goals after 90 minutes", None, "grey"], ["93'", "Red card: Enzo Fernández", None, "accent2"], ["106'", "Ferran Torres scores!", "1 : 0", "accent"]],
         "say": "Ninety minutes, no goals. In the ninety-third minute, Enzo Fernández is sent off. Then, in the hundred and sixth minute: Ferran Torres!"},
        {"type": "bignum", "num": "20:0", "unit": "SHOTS", "ring": 1.0, "lines": [{"text": "before the winner", "size": 60, "color": "grey", "w": "Bold"}],
         "say": "Before the winner, the shots were twenty to zero."},
        {"type": "reveal", "name": ["SPAIN", "CHAMPIONS"], "sub": "Second World Cup after 2010", "facts": [],
         "say": "Spain are world champions for the second time."},
        {"type": "cta", "lines": ["DESERVED?"], "button": "COMMENT BELOW", "follow": "Follow for more stories",
         "say": "Deserved? Tell me in the comments!"}],
    "caption": "World Cup final 2026: 20-0 shots, a red card and a 106th-minute winner 🏆 Deserved? #worldcup #spain #argentina #messi #football",
    "title": "The 2026 World Cup Final in 30 Seconds 🏆 #shorts"
}, 15))

# 6 — Haaland 36 PL goals in a season
TOPICS.append(V(6, "record", {
    "scenes": [
        {"type": "hook", "lines": [{"text": "36 TORE", "size": 190, "color": "accent"}, {"text": "IN EINER SAISON", "size": 100}],
         "say": "Sechsunddreißig Tore in einer einzigen Premier-League-Saison."},
        {"type": "title", "pill": "PREMIER LEAGUE 2022/23", "name": ["ERLING", "HAALAND"], "sub": "Manchester City",
         "cards": [["35", "SPIELE"], ["36", "TORE"], ["4", "HATTRICKS"]],
         "say": "Erling Haaland schaffte das in nur fünfunddreißig Spielen. Mit vier Hattricks."},
        {"type": "compare", "pill": "ALTER REKORD: 34", "head": "Neuer Rekord.", "bars": [["Haaland", "2022/23", 36], ["Shearer", "1994/95", 34], ["Cole", "1993/94", 34]],
         "foot": "Shearer & Cole hatten 42 Spiele.",
         "say": "Den alten Rekord hielten Shearer und Cole mit vierunddreißig Toren. Und die hatten zweiundvierzig Spiele."},
        {"type": "cta", "lines": ["KNACKT ER", "IHN SELBST?"], "sub": "Der Rekord steht bis heute.", "button": "SCHREIB'S IN DIE KOMMENTARE", "follow": "Folge für mehr Rekorde",
         "say": "Der Rekord steht bis heute. Knackt er ihn selbst? Schreib's in die Kommentare!"}],
    "caption": "36 Tore in einer Premier-League-Saison 🤖 Haalands Rekord steht bis heute. #haaland #premierleague #mancity #fußball #rekord",
    "title": "Haaland: 36 Tore in einer Saison 🤖 #shorts"
}, {
    "scenes": [
        {"type": "hook", "lines": [{"text": "36 GOALS", "size": 190, "color": "accent"}, {"text": "IN ONE SEASON", "size": 110}],
         "say": "Thirty-six goals in a single Premier League season."},
        {"type": "title", "pill": "PREMIER LEAGUE 2022/23", "name": ["ERLING", "HAALAND"], "sub": "Manchester City",
         "cards": [["35", "GAMES"], ["36", "GOALS"], ["4", "HAT-TRICKS"]],
         "say": "Erling Haaland did it in just thirty-five games. With four hat-tricks."},
        {"type": "compare", "pill": "OLD RECORD: 34", "head": "New record.", "bars": [["Haaland", "2022/23", 36], ["Shearer", "1994/95", 34], ["Cole", "1993/94", 34]],
         "foot": "Shearer & Cole had 42 games.",
         "say": "The old record was thirty-four, by Shearer and Cole. And they had forty-two games."},
        {"type": "cta", "lines": ["CAN HE", "BEAT IT?"], "sub": "The record still stands.", "button": "COMMENT BELOW", "follow": "Follow for more records",
         "say": "The record still stands. Can he beat his own record? Tell me in the comments!"}],
    "caption": "36 goals in one Premier League season 🤖 Haaland's record still stands. #haaland #premierleague #mancity #football #soccer",
    "title": "Haaland: 36 Goals in One Season 🤖 #shorts"
}, 16))

# 7 — Top 5 fastest to 100 PL goals
TOPICS.append(V(7, "top5", {
    "scenes": [
        {"type": "hook", "lines": [{"text": "100 TORE", "size": 180, "color": "accent"}, {"text": "IN DER PREMIER LEAGUE", "size": 70}, {"text": "Wer war am schnellsten?", "size": 64, "w": "Bold", "color": "grey"}],
         "say": "Wer schoss am schnellsten hundert Tore in der Premier League?"},
        {"type": "ranking", "title": "SPIELE BIS ZUM 100. TOR", "items": [[1, "Erling Haaland", "2025", 111], [2, "Alan Shearer", "1995", 124], [3, "Harry Kane", "2018", 141], [4, "Sergio Agüero", "2016", 147], [5, "Thierry Henry", "2004", 160]],
         "foot": "13 Spiele schneller als Shearer.",
         "say": "Platz fünf: Thierry Henry mit hundertsechzig Spielen. Platz vier: Agüero mit hundertsiebenundvierzig. Platz drei: Harry Kane mit hunderteinundvierzig. Platz zwei: Alan Shearer mit hundertvierundzwanzig. Und Platz eins: Haaland mit nur hundertelf."},
        {"type": "cta", "lines": ["SCHAFFT ER", "DIE 200?"], "button": "SCHREIB'S IN DIE KOMMENTARE", "follow": "Folge für mehr Rekorde",
         "say": "Wann schafft er die zweihundert? Schreib's in die Kommentare!"}],
    "caption": "Die schnellsten 100 Premier-League-Tore ⚡ Haaland brauchte nur 111 Spiele. #haaland #premierleague #kane #henry #fußball #top5",
    "title": "Die schnellsten 100 Premier-League-Tore ⚡ #shorts"
}, {
    "scenes": [
        {"type": "hook", "lines": [{"text": "100 GOALS", "size": 180, "color": "accent"}, {"text": "IN THE PREMIER LEAGUE", "size": 70}, {"text": "Who got there fastest?", "size": 64, "w": "Bold", "color": "grey"}],
         "say": "Who reached a hundred Premier League goals the fastest?"},
        {"type": "ranking", "title": "GAMES TO 100 GOALS", "items": [[1, "Erling Haaland", "2025", 111], [2, "Alan Shearer", "1995", 124], [3, "Harry Kane", "2018", 141], [4, "Sergio Agüero", "2016", 147], [5, "Thierry Henry", "2004", 160]],
         "foot": "13 games faster than Shearer.",
         "say": "Number five: Thierry Henry in a hundred and sixty games. Number four: Agüero in a hundred and forty-seven. Number three: Harry Kane in a hundred and forty-one. Number two: Alan Shearer in a hundred and twenty-four. And number one: Haaland in just a hundred and eleven."},
        {"type": "cta", "lines": ["WHEN DOES", "HE HIT 200?"], "button": "COMMENT BELOW", "follow": "Follow for more records",
         "say": "When will he hit two hundred? Tell me in the comments!"}],
    "caption": "Fastest to 100 Premier League goals ⚡ Haaland needed just 111 games. #haaland #premierleague #kane #henry #football #top5",
    "title": "Fastest to 100 Premier League Goals ⚡ #shorts"
}, 17))

# 8 — Quiz: Jamal Musiala
TOPICS.append(V(8, "quiz", {
    "scenes": [
        {"type": "hook", "lines": [{"text": "WER", "size": 210}, {"text": "BIN ICH?", "size": 180, "color": "accent"}],
         "subs": [{"text": "4 Hinweise. Errätst du's?", "size": 56, "at": .3}],
         "say": "Wer bin ich? Vier Hinweise."},
        {"type": "clues", "head": "HINWEIS {n} / 4", "clues": ["Ich bin 2003 in Stuttgart geboren.", "Aufgewachsen bin ich in England.", "Ich spielte für Englands Jugend.", "Heute spiele ich für Deutschland."],
         "say": "Ich bin zweitausenddrei in Stuttgart geboren. Aufgewachsen bin ich in England. Ich spielte für Englands Jugendteams. Und heute spiele ich für Deutschland. Drei, zwei, eins."},
        {"type": "reveal", "name": ["JAMAL", "MUSIALA"], "sub": "Deutschland", "facts": ["Geboren in Stuttgart, groß geworden in England"],
         "say": "Es ist Jamal Musiala!"},
        {"type": "cta", "lines": ["HAST DU'S", "GEWUSST?"], "button": "SCHREIB'S IN DIE KOMMENTARE", "follow": "Folge für mehr Quizze",
         "say": "Hast du's erraten? Schreib's in die Kommentare!"}],
    "caption": "Wer bin ich? 🤔 Geboren in Stuttgart, aufgewachsen in England. Errätst du's? #quiz #fußball #musiala #dfb #nationalmannschaft",
    "title": "Wer bin ich? Errätst du den DFB-Star? 🤔 #shorts"
}, {
    "scenes": [
        {"type": "hook", "lines": [{"text": "WHO", "size": 210}, {"text": "AM I?", "size": 200, "color": "accent"}],
         "subs": [{"text": "4 clues. Can you guess?", "size": 56, "at": .3}],
         "say": "Who am I? Four clues."},
        {"type": "clues", "head": "CLUE {n} / 4", "clues": ["I was born in Stuttgart in 2003.", "I grew up in England.", "I played for England's youth teams.", "Now I play for Germany."],
         "say": "I was born in Stuttgart in two thousand three. I grew up in England. I played for England's youth teams. But now I play for Germany. Three, two, one."},
        {"type": "reveal", "name": ["JAMAL", "MUSIALA"], "sub": "Germany", "facts": ["Born in Stuttgart, raised in England"],
         "say": "It's Jamal Musiala!"},
        {"type": "cta", "lines": ["DID YOU", "GET IT?"], "button": "COMMENT BELOW", "follow": "Follow for more quizzes",
         "say": "Did you get it? Tell me in the comments!"}],
    "caption": "Who am I? 🤔 Born in Germany, raised in England. Can you guess? #quiz #football #soccer #musiala #germany #england",
    "title": "Who Am I? Guess the Player 🤔 #shorts"
}, 18))

# 9 — Did you know: Kane Ballon d'Or
TOPICS.append(V(9, "fact", {
    "scenes": [
        {"type": "hook", "lines": [{"text": "WUSSTEST", "size": 150}, {"text": "DU?", "size": 220, "color": "accent"}],
         "subs": [{"text": "Harry Kane: erster englischer", "size": 56, "at": .35}, {"text": "Ballon-d'Or-Sieger seit 25 Jahren", "size": 56, "at": .35}],
         "say": "Wusstest du, dass Harry Kane der erste Engländer seit fünfundzwanzig Jahren ist, der den Ballon d'Or gewonnen hat?"},
        {"type": "bignum", "num": "25", "unit": "JAHRE", "ring": 1.0,
         "lines": [{"text": "Michael Owen · 2001", "size": 60, "color": "grey"}, {"text": "Harry Kane · 2026", "size": 66, "color": "accent"}],
         "say": "Der letzte war Michael Owen im Jahr zweitausendeins."},
        {"type": "ranking", "title": "BALLON D'OR 2026", "items": [[1, "Harry Kane", "FC Bayern · England", "1"], [2, "Kylian Mbappé", "Real Madrid · Frankreich", "2"], [3, "Lamine Yamal", "FC Barcelona · Spanien", "3"]],
         "say": "Der Bayern-Stürmer setzte sich gegen Mbappé und Lamine Yamal durch."},
        {"type": "cta", "lines": ["VERDIENT?"], "button": "SCHREIB'S IN DIE KOMMENTARE", "follow": "Folge für mehr Fakten",
         "say": "Verdient? Schreib's in die Kommentare!"}],
    "caption": "Harry Kane: der erste englische Ballon-d'Or-Sieger seit Michael Owen 2001 🏆 Verdient? #kane #ballondor #fcbayern #fußball",
    "title": "Harry Kane gewinnt den Ballon d'Or 🏆 #shorts"
}, {
    "scenes": [
        {"type": "hook", "lines": [{"text": "DID YOU", "size": 160}, {"text": "KNOW?", "size": 200, "color": "accent"}],
         "subs": [{"text": "Harry Kane: the first English", "size": 56, "at": .35}, {"text": "Ballon d'Or winner in 25 years", "size": 56, "at": .35}],
         "say": "Did you know Harry Kane is the first Englishman in twenty-five years to win the Ballon d'Or?"},
        {"type": "bignum", "num": "25", "unit": "YEARS", "ring": 1.0,
         "lines": [{"text": "Michael Owen · 2001", "size": 60, "color": "grey"}, {"text": "Harry Kane · 2026", "size": 66, "color": "accent"}],
         "say": "The last one was Michael Owen, back in two thousand one."},
        {"type": "ranking", "title": "BALLON D'OR 2026", "items": [[1, "Harry Kane", "Bayern Munich · England", "1"], [2, "Kylian Mbappé", "Real Madrid · France", "2"], [3, "Lamine Yamal", "Barcelona · Spain", "3"]],
         "say": "The Bayern striker beat Mbappé and Lamine Yamal to the award."},
        {"type": "cta", "lines": ["DESERVED?"], "button": "COMMENT BELOW", "follow": "Follow for more facts",
         "say": "Deserved? Tell me in the comments!"}],
    "caption": "Harry Kane: the first English Ballon d'Or winner since Michael Owen in 2001 🏆 Deserved? #kane #ballondor #england #football",
    "title": "Harry Kane Wins the Ballon d'Or 🏆 #shorts"
}, 19))

# 10 — Story: 2022 final
TOPICS.append(V(10, "story", {
    "scenes": [
        {"type": "hook", "lines": [{"text": "WM-FINALE", "size": 150}, {"text": "2022", "size": 220, "color": "accent"}],
         "subs": [{"text": "Das verrückteste Finale ever?", "size": 60, "at": .3}],
         "say": "WM-Finale zweitausendzweiundzwanzig. Das verrückteste Finale aller Zeiten?"},
        {"type": "timeline", "head": "ARGENTINIEN – FRANKREICH", "teams": ["ARG", "FRA"], "start": "0 : 0",
         "events": [["36'", "Argentinien führt 2:0", "2 : 0", "text"], ["81'", "Mbappé: 2 Tore in 97 Sekunden", "2 : 2", "accent2"], ["108'", "Messi trifft zum 3:2", "3 : 2", "text"], ["118'", "Mbappé: Hattrick!", "3 : 3", "accent"]],
         "say": "Argentinien führt zwei zu null. Dann trifft Mbappé zweimal in siebenundneunzig Sekunden. Messi bringt Argentinien wieder in Führung. Doch Mbappé macht den Hattrick."},
        {"type": "reveal", "name": ["ELFMETER-", "SCHIESSEN"], "sub": "Argentinien gewinnt 4:2", "facts": ["Messi ist endlich Weltmeister"],
         "say": "Im Elfmeterschießen gewinnt Argentinien. Messi ist endlich Weltmeister."},
        {"type": "cta", "lines": ["BESTES", "FINALE EVER?"], "button": "SCHREIB'S IN DIE KOMMENTARE", "follow": "Folge für mehr Geschichten",
         "say": "Das beste Finale aller Zeiten? Schreib's in die Kommentare!"}],
    "caption": "WM-Finale 2022: 3:3, Mbappé-Hattrick, Elfmeterschießen 🤯 Das beste Finale aller Zeiten? #messi #mbappe #wm2022 #fußball",
    "title": "Das verrückteste WM-Finale aller Zeiten? 🤯 #shorts"
}, {
    "scenes": [
        {"type": "hook", "lines": [{"text": "WORLD CUP", "size": 150}, {"text": "FINAL 2022", "size": 160, "color": "accent"}],
         "subs": [{"text": "The craziest final ever?", "size": 60, "at": .3}],
         "say": "The 2022 World Cup final. The craziest final of all time?"},
        {"type": "timeline", "head": "ARGENTINA – FRANCE", "teams": ["ARG", "FRA"], "start": "0 : 0",
         "events": [["36'", "Argentina lead 2-0", "2 : 0", "text"], ["81'", "Mbappé: 2 goals in 97 seconds", "2 : 2", "accent2"], ["108'", "Messi makes it 3-2", "3 : 2", "text"], ["118'", "Mbappé: hat-trick!", "3 : 3", "accent"]],
         "say": "Argentina lead two-nil. Then Mbappé scores twice in ninety-seven seconds. Messi puts Argentina back in front. But Mbappé completes his hat-trick."},
        {"type": "reveal", "name": ["PENALTY", "SHOOTOUT"], "sub": "Argentina win 4-2", "facts": ["Messi is finally world champion"],
         "say": "Argentina win the shootout. Messi is finally world champion."},
        {"type": "cta", "lines": ["BEST FINAL", "EVER?"], "button": "COMMENT BELOW", "follow": "Follow for more stories",
         "say": "Best final ever? Tell me in the comments!"}],
    "caption": "World Cup final 2022: 3-3, a Mbappé hat-trick and penalties 🤯 Best final ever? #messi #mbappe #worldcup #football #soccer",
    "title": "The Craziest World Cup Final Ever? 🤯 #shorts"
}, 20))

if __name__ == "__main__":
    os.makedirs("../specs", exist_ok=True)
    tot = {"de": 0, "en": 0}
    for tp in TOPICS:
        for lang in ("de", "en"):
            s = dict(tp[lang]); s["lang"] = lang; s["seed"] = tp["seed"]; s["day"] = tp["day"]; s["format"] = tp["format"]
            json.dump(s, open(f"../specs/day{tp['day']:02d}_{lang}.json", "w"), ensure_ascii=False, indent=1)
            tot[lang] += sum(len(sc["say"]) for sc in s["scenes"])
    print(tot)
