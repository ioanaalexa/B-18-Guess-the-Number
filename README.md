# Guess the Number

Un joc de ghicit numere în arhitectură client-server, scris în Python, în care serverul și clientul comunică prin TCP folosind un protocol simplu, bazat pe text.

## Cum funcționează jocul

Serverul alege în secret un număr între 0 și 500. Jucătorul (clientul) încearcă să-l ghicească, iar după fiecare încercare serverul spune dacă numărul ales este prea mic, prea mare sau corect.

O execuție a clientului reprezintă o **sesiune** care poate conține mai multe runde. La finalul sesiunii se afișează cel mai bun scor, adică cel mai mic număr de încercări în care a fost ghicit numărul.

## Structura proiectului

- `game.py`: logica jocului (numărul secret, numărătoarea încercărilor, cel mai bun scor, validarea comenzilor). Nu depinde de rețea, deci poate fi testat singur.
- `server.py`: serverul TCP. Acceptă conexiuni și folosește logica din `game.py` pentru a răspunde clienților.
- `client.py`: interfața din linia de comandă pentru jucător.

## Protocolul de comunicare

Mesajele sunt linii de text, trimise pe rând.

| Client trimite | Server răspunde |
|---|---|
| `START` | `READY` (rundă nouă, număr secret generat) |
| `GUESS <număr>` | `TOO_LOW`, `TOO_HIGH` sau `CORRECT <încercări> <cel_mai_bun>` |
| `GUESS` invalid (text, număr în afara 0-500) | `ERROR Invalid input` |
| `GUESS` fără rundă activă | `ERROR Send START first` |
| `QUIT` | `Your best score this session: N attempts` |

## Tratarea erorilor

Serverul nu închide conexiunea când primește o comandă greșită. Răspunde cu un mesaj scurt de eroare, iar jucătorul poate continua. Clientul afișează acest mesaj ca avertisment.

## Rezumatul sesiunii

Când jucătorul alege să nu mai joace, clientul trimite `QUIT`, iar serverul răspunde cu scorul cel mai bun al sesiunii, pe care clientul îl afișează.

## Cum se rulează

Ai nevoie de Python 3 și de două terminale.

Terminal 1 (serverul):

    python3 server.py

Terminal 2 (clientul):

    python3 client.py

Testarea logicii jocului, fără rețea (joacă automat 3 runde):

    python3 game.py

## Exemplu de sesiune

    Introdu un număr (0-500): 250
    The number is lower.
    Introdu un număr (0-500): abc
    Warning: Invalid input
    Introdu un număr (0-500): 120
    Correct! You found it in 3 attempts. Best: 3 attempts.
    Play again? (y/n): n
    Your best score this session: 3 attempts
