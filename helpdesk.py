import mysql.connector
import bcrypt
import getpass


# Établir une connexion
connexion = mysql.connector.connect(    
host="localhost",    
user="root", # nom d'utilisateur MySQL    
password="Root@1234", # mot de passe MySQL    
database="Helpdesk"
)
if connexion.is_connected():
    print("Connected to MySQL database")


def create_utilisateur(nom, prenom, email, password):
    """la creation des utilisateurs"""

    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

    cursor = connexion.cursor()
    query = """INSERT INTO Utilisateurs(nom, prenom, email, password) VALUES (%s, %s, %s, %s)"""
    cursor.execute(query, (nom, prenom, email, hashed.decode('utf-8')))
    connexion.commit()
    print(f"Utilisateur {nom} {prenom} créer avec succé. ")

# create_utilisateur('khalil', 'samb', 'kh@gmail.com', 'khalil') first creation en bcrypt


def read_utilisateur():
    """Liste des utilisateur"""
    cursor =  connexion.cursor()
    query = """SELECT nom, prenom, email, role, date_creation FROM Utilisateurs"""
    cursor.execute(query)
    for row in cursor.fetchall():
        print(row)

def create_ticket(titre, description, niveau, id_utilisateur):
    """la creation des Tickets"""
    cursor = connexion.cursor()
    query = """INSERT INTO Tickets(titre, description, niveau, id_utilisateur) VALUES (%s, %s, %s, %s)"""
    cursor.execute(query, (titre, description, niveau, id_utilisateur))
    connexion.commit()
    print(f"ticket créer avec succées. ")

def read_ticket(id_utilisateur):
    """liste des tickets"""
    if check_action(id_utilisateur, "read_ticket"):
        cursor = connexion.cursor()
        query = """SELECT * FROM Tickets"""
        cursor.execute(query)
        for row in cursor.fetchall():
            print(row)
    else:
        print("Accès refusé : vous n'avez pas les droits pour lire les tickets.")     # cursor = connexion.cursor()
    
def modification_etat(id_utilisateur):
    """Modifier l'etat d'un Tcket """
    cursor = connexion.cursor()
    query = """SELECT role FROM Utilisateurs WHERE id_utilisateur = %s """
    cursor.execute(query,(id_utilisateur,))
    role = cursor.fetchone()

    id_ticket = int(input("Entrez l'ID du ticket à modifier: "))
    nouvel_etat = input("Entrez le nouvel état ('en attente', 'en cour', 'resolu'): ")


    if role[0]=="admin":
        query ="""UPDATE Tickets SET etat = %s WHERE id_ticket = %s"""
        cursor.execute(query, (nouvel_etat, id_ticket))
        connexion.commit()
        print("Etat du ticket modifié avec succés.")
    else:
        print("Seul un administrateur peut modifier l'etat des tickets. ")
        exit()
   



def afficher_utilisateur_ticket(id_utilisateur):
    """lister les tickets de chaque utilisateurs"""
    cursor = connexion.cursor()
    query = """SELECT id_ticket, titre, description, etat, date_creation
                FROM Tickets 
                WHERE id_utilisateur = %s
            """
    cursor.execute(query, (id_utilisateur,))
    resultat=cursor.fetchall()
       
    if resultat:
        print(f"les Tickets de l'utilisateur {id_utilisateur}:")
        for row in resultat:
            print(f"id: {row[0]}, titre: {row[1]}, etat: {row[3]}, date: {row[4]}")
    else:
        print("Aucun tickets prouvé pour cette utilisateur. ")

def modifier_role( role, id_utilisateur):
    """Modifier le role d'un utilisateur"""
    cursor = connexion.cursor()
    query = "UPDATE Utilisateurs SET role = %s WHERE id_utilisateur= %s"
    cursor.execute(query, (role, id_utilisateur))
    connexion.commit()
    print(f"Le rôle de l'utilisateur {id_utilisateur} a été mis à jour en {role}.")


def check_action(id_utilisateur, action):
    """Fonction qui permet de lire instantanément le role dans la base de donnée"""
    cursor = connexion.cursor()
    query = """SELECT role FROM Utilisateurs WHERE id_utilisateur = %s"""
    cursor.execute(query, (id_utilisateur,))
    resultat = cursor.fetchone()
    if not resultat:
        return False
    
    role = resultat[0]
    #le dictionnaire de valeur (liste) avec les action 
    permissions ={
        "admin": ["read_ticket", "create_user", "modify_role"], 
        "simple": ["create_ticket", "read_own_ticket"]
    }
    return action in permissions.get(role, [])




def menu_admin(id_utilisateur):
    """Le menu pour un administrateur"""
    while True:
        print("\n==== Menu Administrateur =====")
        print("1. Afficher les utilisateurs")
        print("2. Création de tickets")
        print("3. Afficher tous les tickets")
        print("4. Modifier l'état d'un ticket")
        print("5. Afficher mes tickets et voir leurs états")
        print("6. Modifier un rôle")
        print("0. Quitter")

        choix = input("Veuillez choisir un numéro: ").strip()

        if choix == "1":
            if check_action(id_utilisateur, "read_ticket"):
                read_utilisateur()
            else:
                print("Accès refusé : vous n'avez pas les droits pour afficher les utilisateurs.")

        elif choix == "2":
            if check_action(id_utilisateur, "create_ticket"):
                titre = input("Quelle est votre problème: ").strip()
                description = input("Une petite description: ").strip()
                niveau = input("Quel est le niveau de votre problème ('niv1', 'niv2', 'niv3'): ").strip()
                create_ticket(titre, description, niveau, id_utilisateur)
            else:
                print("Accès refusé : vous n'avez pas les droits pour créer un ticket.")

        elif choix == "3":
            if check_action(id_utilisateur, "read_ticket"):
                print("VOICI la liste des tickets :")
                read_ticket(id_utilisateur)
            else:
                print("Accès refusé : vous n'avez pas les droits pour afficher tous les tickets.")

        elif choix == "4":
            if check_action(id_utilisateur, "modify_ticket"):
                modification_etat(id_utilisateur)
            else:
                print("Accès refusé : vous n'avez pas les droits pour modifier l'état d'un ticket.")

        elif choix == "5":
            if check_action(id_utilisateur, "read_own_ticket"):
                afficher_utilisateur_ticket(id_utilisateur)
            else:
                print("Accès refusé : vous n'avez pas les droits pour lire vos tickets.")

        elif choix == "6":
            if check_action(id_utilisateur, "modify_role"):
                role = input("Entrez le nouveau rôle: ").strip()
                id_modif = int(input("Entrez l'id de l'utilisateur à modifier: ").strip())
                modifier_role(role, id_modif)
            else:
                print("Accès refusé : vous n'avez pas les droits pour modifier un rôle.")

        elif choix == "0":
            print("Retour au menu principal.")
            menu()

        else:
            print("Choix invalide ! Réessayez.")


def menu_simple(id_utilisateur):
    """Le menu d'un simple utilisateur"""
    while True:
        print("\n==== menu principale =====")
        print("1. la creation de tickets")
        print("2. Affichez mes tickets et voir leurs etats")
        print("0. Quitter")

        choix = input("Veuillez choisir un numéro: ").strip()

        if choix == "1":
            if check_action(id_utilisateur, "create_ticket"):
                titre = input("Quelle est votre probleme: ").strip()
                description = input("Une petite description: ").strip()
                niveau = input("quelle est le niveau de votre probleme ('niv1', 'niv2', 'niv3'): ").strip()
                create_ticket(titre, description, niveau, id_utilisateur)

        elif choix =="2":
            if check_action(id_utilisateur, "read_own_ticket"):
                afficher_utilisateur_ticket(id_utilisateur)
            else:
                print("Accès refusé : vous n'avez pas les droits pour lire vos tickets.")
        
        elif choix == "0":
            print("Retour au menu principal.")
            menu()

        else:
            print("choix invalide! Reessayer")
            



def Connexion(): 
    """Verification de l'utilisateur """ 
    cursor = connexion.cursor() 
    while True:
        email = input("Enter your email: ").strip() 
        password = input("Enter your password: ").strip()
        
        query = """SELECT * FROM Utilisateurs WHERE email = %s """ 
        cursor.execute(query, (email,)) 
        user = cursor.fetchone() 
        
        if user:
            id_utilisateur = user[0]
            email= user[3] 
            pw = user[4].encode('utf-8')
            role =user[5]
            
            if bcrypt.checkpw(password.encode('utf-8'), pw):
                if role =="admin" :  
                    print(f"Bienvenue trés chere {email} administrateur ") 
                    menu_admin(id_utilisateur)
            
                elif role == "simple":
                    print(f"bienvenue {email} simple")
                    menu_simple(id_utilisateur)

        else: 
            print("Invalid email or password.Veillez réessayer!!")


def menu():
    """Menu principale"""
    while True:
        print("============WELCOME TO TICKETS SOLUTION============")
        print("1. INSCRIPTION")
        print("2. CONNEXION")
        print("0.QUITTER")

        choix = input("Veuillez choisir un numéro: ").strip()

        if choix =="1":
            nom = input("Entrez votre nom: ").strip()
            prenom = input("Entrez votre prenom: ").strip()
            email = input("Entrez votre Email:").strip()
            password = input("Definir un Mot de passe: ").strip()
            create_utilisateur(nom, prenom, email, password)
        
        elif choix =="2":
            Connexion()

        elif choix =="0":
            print("Merci d'avoir utiliser notre appli")
            exit()


        else:
            print("choix invalide! Reessayer")
menu()