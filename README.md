# Technical Journal

Portale editoriale per pubblicare note di progettazione, analisi e decisioni tecniche. Evoluzione del vecchio esercizio Django: bozze private, pubblicazione programmata, ricerca, filtro per argomento, paginazione e feed RSS. La redazione avviene tramite Django Admin con autenticazione e protezione CSRF; i lettori non hanno endpoint di scrittura.

## Avvio locale

Python 3.12+, Django 5.2 LTS. Non contiene database o account precompilati.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
export DJANGO_SECRET_KEY="$(.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(64))')"
.venv/bin/python manage.py migrate
.venv/bin/python manage.py createsuperuser
.venv/bin/python manage.py runserver 127.0.0.1:8000
```

Aprire `/admin/` per creare note. Una nota è pubblica solo se lo stato è `published` e la data di pubblicazione è già trascorsa. Le bozze e le note future sono escluse da ricerca, dettaglio e RSS. Le note già salvate conservano il formato testo. Per una nuova nota,
la redazione può scegliere Markdown per usare titoli, liste, link, tabelle
e blocchi di codice. Il renderer disattiva l’HTML incorporato e le immagini
esterne. Dopo aver salvato, il link **Apri anteprima della nota salvata**
mostra il risultato solo agli utenti con accesso alla nota in redazione.

Le note Markdown generano un indice dai titoli con collegamenti diretti alle
sezioni. Nella pagina di lettura trovi anche il tempo stimato, il tema notturno
e la copia dei blocchi di codice sui browser che supportano gli appunti.
L’indice e il testo sono disponibili anche senza JavaScript.

Dopo l’aggiornamento, eseguire `python manage.py migrate` prima di avviare
il sito. Eseguire anche `python manage.py collectstatic --noinput` quando
si distribuiscono gli asset tramite un server web.

## Verifica

Con la chiave d'ambiente impostata: `.venv/bin/python manage.py test` e `.venv/bin/python manage.py check`.

SQLite è adatto a un piccolo sito editoriale. Per una distribuzione Internet occorre un server WSGI, un proxy HTTPS, statici serviti correttamente, `DJANGO_ALLOWED_HOSTS`, `DJANGO_SECURE_COOKIES=1`, backup, monitoraggio e limitazione dei tentativi di accesso a livello di proxy. `runserver` serve solo per lo sviluppo. Nessun CMS di terze parti o caricamento di file utente incluso. I dati del vecchio schema non sono migrati automaticamente.

## Pulizia del repository

Il nuovo albero non contiene il vecchio SQLite, bytecode o chiavi hardcoded. La cronologia precedente contiene una chiave Django di sviluppo e un database: non considerare quella chiave riutilizzabile e non assumere che la rimozione dal branch corrente cancelli la cronologia. La bonifica storica/creazione di un repository pulito è un passaggio distinto dalla revisione del codice.

## Registro delle decisioni

Da una nota salvata scegli **Registra la decisione**. Scrivi la conclusione e
la condizione concreta che la farebbe cambiare. Puoi indicare una data di
riesame. In **Apri decisione e riesami** registra poi l’esito, l’osservazione che
lo giustifica, una fonte HTTP/HTTPS e, quando la decisione è superata, una nota
successiva. La pagina pubblica mostra gli esiti alla data corrente e collega
soltanto note già pubblicate. In redazione si possono correggere le voci.
