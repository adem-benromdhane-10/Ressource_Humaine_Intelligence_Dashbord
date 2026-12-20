"""
create_user.py - Gestion des comptes (à lancer depuis le dossier hr-api)

  python create_user.py creer salma --role admin
  python create_user.py creer hr1 --role hr
  python create_user.py creer manager1 --role manager
  python create_user.py mot-de-passe hr1
  python create_user.py desactiver manager1
  python create_user.py activer manager1
  python create_user.py liste

Le mot de passe est demandé en saisie masquée : il n'apparaît ni à l'écran ni dans l'historique.
"""
import argparse
import getpass
import sqlite3
import sys
from contextlib import closing

import auth

MIN_LENGTH = 10


def ask_password() -> str:
    while True:
        p1 = getpass.getpass("Mot de passe : ")
        if len(p1) < MIN_LENGTH:
            print(f"Au moins {MIN_LENGTH} caractères.")
            continue
        if p1 != getpass.getpass("Confirmer : "):
            print("Les deux saisies diffèrent.")
            continue
        return p1


def main() -> int:
    ap = argparse.ArgumentParser(description="Gestion des comptes HR Intelligence")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("creer"); c.add_argument("username"); c.add_argument("--role", required=True, choices=auth.ROLES)
    sub.add_parser("mot-de-passe").add_argument("username")
    sub.add_parser("desactiver").add_argument("username")
    sub.add_parser("activer").add_argument("username")
    sub.add_parser("liste")
    a = ap.parse_args()

    if a.cmd == "creer":
        try:
            auth.create_user(a.username, ask_password(), a.role)
        except sqlite3.IntegrityError:
            print(f"Le compte '{a.username}' existe déjà.")
            return 1
        print(f"Compte '{a.username.lower()}' créé avec le rôle {a.role}.")
    elif a.cmd == "mot-de-passe":
        if not auth.update_user(a.username, password=ask_password()):
            print("Compte introuvable."); return 1
        print("Mot de passe modifié.")
    elif a.cmd in ("desactiver", "activer"):
        if not auth.update_user(a.username, active=(a.cmd == "activer")):
            print("Compte introuvable."); return 1
        print(f"Compte {a.cmd}.".replace("desactiver", "désactivé").replace("activer", "activé"))
    elif a.cmd == "liste":
        with closing(auth._connect()) as conn:
            rows = conn.execute("SELECT username, role, is_active FROM users ORDER BY username").fetchall()
        for r in rows:
            print(f"{r['username']:20s} {r['role']:8s} {'actif' if r['is_active'] else 'désactivé'}")
        if not rows:
            print("Aucun compte.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
