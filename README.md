# Convertitore HEX — attenuazione → comando

*Tornado Laboratori* — piccola utility che converte un valore di attenuazione in dB nel byte esadecimale da inserire nel comando seriale di un attenuatore programmabile. Python, PySide6.

## Come funziona

Il comando ha formato fisso:

```
7E 7E 01 00 01 XX 0A 0D
```

dove `XX` è il byte di attenuazione:

```
XX = attenuazione [dB] / 0,5
```

Esempi: 10 dB → `14`; 31,5 dB → `3F`; 0,5 dB → `01`.

Il programma accetta solo valori **non negativi a passi di 0,5 dB** che entrino in un byte (0 … 127,5 dB), altrimenti mostra l'errore. Mostra valore decimale, byte HEX e stringa comando completa, con pulsanti **Copia HEX**, **Copia comando**, **Reset**.

## Installazione e avvio

```bash
pip install PySide6
python attenuatore_gui.py
```

`Convertitore HEX.spec` è la configurazione PyInstaller per l'eseguibile Windows.

## Font

L'interfaccia usa il font bitmap *Perfect DOS VGA 437*, caricato da `font/` se presente. Il font **non è incluso** in questo repository: senza di esso l'app usa il font di sistema.

## Licenza

Vedi `LICENSE`.
