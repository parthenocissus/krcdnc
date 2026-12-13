# 21:33 — podešavanje lozinke za uredništvo
#
#   cd /home/uros/krc/krcdnc
#   /home/uros/krc/krcenv/bin/python -m atlas2133.lozinka
#
# Pita za lozinku (dvaput, ne prikazuje je dok kucaš) i u 2133-podaci/podesavanja.json
# upisuje samo njen heš. Sama lozinka se nigde ne čuva. Posle toga: sudo systemctl restart krcdnc

import os
import sys
import json
import getpass
import secrets

from werkzeug.security import generate_password_hash

from . import podesavanja as P
from . import skladiste as S


def main():
    print("Podaci atlasa 21:33 su u: " + P.PODACI)
    l1 = getpass.getpass("Nova lozinka za uredništvo: ")
    if len(l1) < 8:
        print("Lozinka mora imati bar 8 znakova. Ništa nije promenjeno.")
        sys.exit(1)
    l2 = getpass.getpass("Ponovi lozinku: ")
    if l1 != l2:
        print("Lozinke se ne poklapaju. Ništa nije promenjeno.")
        sys.exit(1)
    with S.zakljucano():
        pod = P.procitaj_podesavanja()
        pod["lozinka_hash"] = generate_password_hash(l1)
        pod.setdefault("tajni_kljuc", secrets.token_hex(32))
        S.pisi("podesavanja.json", pod)
        try:
            os.chmod(P.putanja("podesavanja.json"), 0o600)   # samo vlasnik sme da čita
        except OSError:
            pass
    print("Gotovo. Lozinka je podešena (sačuvan je samo njen heš).")
    print("Na serveru sada pokreni: sudo systemctl restart krcdnc")


if __name__ == "__main__":
    main()
