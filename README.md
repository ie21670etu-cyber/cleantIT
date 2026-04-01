# 🧼 CleanIT - Système de Gestion de Nettoyage

## 📋 Vue d'ensemble

CleanIT est une application web complète pour la gestion de services de nettoyage (voitures, meubles, etc.) développée avec Django. Le système permet de gérer les commandes, les clients, les tarifs, les transactions et générer des tickets/reçus.

## 🏗️ Architecture Technique

### **Technologies utilisées**
- **Backend** : Django 6.0.3 (Python)
- **Frontend** : HTML5, CSS3, Bootstrap 5, JavaScript
- **Base de données** : SQLite (développement) / PostgreSQL (production)
- **PDF** : ReportLab pour les tickets et reçus
- **Authentification** : Systeme d'utilisateurs Django

### **Structure du projet**
```
cleanCleanit/
├── apps/
│   ├── core/           # Configuration principale, permissions, mixins
│   ├── clients/        # Gestion des clients
│   ├── lavage_auto/    # Nettoyage de véhicules
│   ├── lavage_meuble/  # Nettoyage de meubles (domicile + magasin)
│   ├── tarifs/         # Configuration des tarifs
│   ├── caisse/         # Gestion des transactions et paiements
│   └── rapports/       # Rapports et statistiques
├── config/             # Configuration Django
├── templates/          # Templates globaux
└── static/           # Fichiers statiques
```

## 🚀 Modules Principaux

### **1. Module Lavage Auto**
- **Fonctionnalités** : Gestion du nettoyage de véhicules
- **Vues** : Liste, création, détails, statuts, tickets, reçus
- **Modèles** : `CommandeAutoModel`, `ArticleAutoModel`
- **URL** : `/lavage-auto/`

### **2. Module Lavage Meuble** ⭐ *Module principal*
- **Fonctionnalités** : Nettoyage de meubles à domicile et en dépôt
- **Deux types** :
  - **Domicile** : Intervention au domicile du client
  - **Magasin** : Dépôt en magasin avec retrait ultérieur
- **Modèles** : `CommandeDomicileModel`, `CommandeMagasinModel`, `ArticleMeubleModel`
- **URL** : `/lavage-meuble/`

#### **Module Dépôt Magasin - Récemment développé**
```python
# Vues principales
- MagasinListView     # Liste des dépôts magasin
- MagasinCreateView    # Création de nouveaux dépôts
- MagasinDetailView    # Détails d'un dépôt
- MagasinStatutView    # Changement de statut
- MagasinTicketView    # Génération ticket de dépôt
- MagasinRecuView      # Génération reçu final
- PrestationsMeubleAPIView  # API pour prestations dynamiques
```

### **3. Module Tarifs**
- **Fonctionnalités** : Configuration des prix par type et prestation
- **Modèles** : `TypeMeubleModel`, `PrestationMeubleModel`, `TarifMeubleModel`
- **Calcul automatique** : Surface × Prix/m²

### **4. Module Caisse**
- **Fonctionnalités** : Gestion des transactions, encaissements
- **Modèles** : `TransactionModel`, `JournalCaisseModel`

## 🔄 Workflow Métier

### **Workflow Dépôt Magasin**
```
1. Création commande → 2. Dépôt en magasin → 3. Nettoyage 
→ 4. Prêt → 5. Retrait client → 6. Solde réglé
```

**Statuts possibles** : `depose` → `nettoyage` → `pret` → `recupere`

### **Calcul des prix**
```
Surface = Longueur × Largeur (m²)
Total = Surface × Prix/m²
Exemple : 2m × 3m = 6m² × 500 MRU = 3000 MRU
```

## 🎯 Fonctionnalités Clés

### **✅ Fonctionnalités implémentées**
- 📝 **Gestion complète des commandes** (auto + meuble)
- 🏠 **Deux modes de service** (domicile + magasin)
- 💰 **Calcul automatique des prix** en temps réel
- 📱 **Interface responsive** Bootstrap 5
- 🎫 **Génération PDF** (tickets + reçus)
- 💳 **Gestion des transactions** et paiements
- 📊 **Tableaux de bord** et rapports
- 🔐 **Système de permissions** par rôle
- 🏷️ **Références automatiques** (MAG-XXXXXX)

### **🔧 Points techniques notables**
- **Pattern Repository/Service** : Séparation des couches métiers
- **Formulaires dynamiques** : Ajout/suppression d'articles en JS
- **API REST** : Chargement dynamique des prestations
- **Validation robuste** : Double validation (JS + Python)
- **Gestion d'erreurs** : Messages clairs et logging

## 📁 Fichiers importants récents

### **Module Lavage Meuble**
```python
# apps/lavage_meuble/views.py
- MagasinCreateView          # Formulaire création dépôt
- PrestationsMeubleAPIView    # API prestations dynamiques

# apps/lavage_meuble/services.py  
- CommandeMagasinService.creer_commande()  # Logique métier

# apps/lavage_meuble/templates/lavage_meuble/
- mag_create.html           # Formulaire création avec calcul auto
- mag_detail.html           # Page détails commande
- mag_ticket.html           # Ticket de dépôt (PDF)
- mag_recu.html            # Reçu final (PDF)
```

## 🚀 Lancement du projet

### **Installation**
```bash
# Cloner le projet
git clone <repository-url>
cd cleanCleanit

# Environnement virtuel
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Dépendances
pip install -r requirements.txt

# Migration
python manage.py migrate

# Utilisateur admin
python manage.py createsuperuser
```

### **Démarrage**
```bash
python manage.py runserver
# Accès : http://127.0.0.1:8000/
# Admin : http://127.0.0.1:8000/admin/
```

## 👥 Utilisateurs et Permissions

### **Rôles définis**
- **Admin** : Accès complet à tous les modules
- **Caissier** : Gestion des transactions et paiements
- **Opérateur** : Création et gestion des commandes
- **Superviseur** : Rapports et supervision

### **Mixins de permissions**
```python
LavageMeublePermissionMixin    # Module lavage meuble
CreateCommandeRequiredMixin    # Création de commandes
DashboardRequiredMixin        # Accès tableau de bord
```

## 🎨 Interface Utilisateur

### **Design**
- **Framework** : Bootstrap 5
- **Icônes** : Font Awesome
- **Couleurs** : Bleu principal (#0d6efd), vert succès, rouge erreur
- **Responsive** : Mobile-first design

### **Expérience utilisateur**
- **Calcul en temps réel** : Mise à jour instantanée des totaux
- **Messages feedback** : Notifications claires (succès/erreur)
- **Navigation intuitive** : Fil d'Ariane et menus logiques
- **Formulaires dynamiques** : Ajout/suppression d'articles

## 📊 Gestion des tarifs

### **Configuration**
```python
# Types de meubles
- Tapis, Canapé, Fauteuil, Matelas, Siège auto, etc.

# Prestations  
- Nettoyage standard, Nettoyage profond, Traitement anti-taches

# Tarification
- Prix au m² par type de meuble × prestation
- Exemple : Tapis + Nettoyage standard = 500 MRU/m²
```

## 🎫 Génération PDF

### **Tickets et reçus**
- **Ticket de dépôt** : Remis au client lors du dépôt
- **Reçu final** : Remis lors du retrait et paiement
- **Technologie** : ReportLab (Python)
- **Format** : A4, en-tête, pied de page

## 🔧 Configuration requise

### **Données à configurer**
1. **Types de meubles** : `/admin/tarifs/typemeublemodel/`
2. **Prestations** : `/admin/tarifs/prestationmeublemodel/`
3. **Tarifs** : `/admin/tarifs/tarifmeublemodel/`
4. **Utilisateurs** : `/admin/auth/user/`

### **Paramètres système**
- **Devise** : MRU (Ouguiya mauritanien)
- **Références** : Format MAG-XXXXXX pour magasin
- **Statuts workflow** : Configurable dans les modèles

## 🚧 Améliorations récentes

### **Module Dépôt Magasin (dernières semaines)**
- ✅ **Formulaire création** : Interface complète avec calcul auto
- ✅ **API prestations** : Chargement dynamique optimisé
- ✅ **Validation robuste** : Gestion des erreurs float
- ✅ **Templates PDF** : Tickets et reçus fonctionnels
- ✅ **Optimisation** : Limite de 10 tarifs par type
- ✅ **Debugging** : Logs détaillés pour dépannage

### **Problèmes résolus**
- 🐛 **Erreur float** : `could not convert string to float: ''`
- 🐛 **Calcul auto** : Prix non affichés
- 🐛 **API lente** : 72 tarifs → optimisé à 10
- 🐛 **Formulaire vide** : Ajout données par défaut

## 📈 Statistiques et Rapports

### **Tableaux de bord**
- **Chiffre d'affaires** : Journalier, mensuel, annuel
- **Commandes par statut** : En cours, terminées, en attente
- **Services populaires** : Types et prestations plus demandés
- **Performance** : Temps moyen de traitement

## 🔄 Workflow de développement

### **Pattern Repository/Service**
```python
# Repository : Accès aux données
class CommandeMagasinRepository:
    @staticmethod
    def create(data): pass
    @staticmethod  
    def get_all(): pass

# Service : Logique métier
class CommandeMagasinService:
    @staticmethod
    def creer_commande(data, articles, user): pass
```

### **Gestion des erreurs**
```python
try:
    # Logique métier
    result = service.process(data)
except ValidationError as e:
    messages.error(request, str(e))
except Exception as e:
    logger.error(f"Erreur inattendue: {e}")
    messages.error(request, "Erreur système")
```

## 🚀 Déploiement

### **Production**
- **Serveur web** : Gunicorn + Nginx
- **Base de données** : PostgreSQL
- **Fichiers statiques** : Whitenoise
- **HTTPS** : Certificat SSL

### **Variables d'environnement**
```bash
DEBUG=False
SECRET_KEY=<clé-secrète>
DATABASE_URL=postgresql://user:pass@host/db
ALLOWED_HOSTS=domaine.com
```

## 📝 Notes pour développeurs

### **Points d'attention**
- **Calcul des prix** : Double validation (JS + Python)
- **Permissions** : Vérifier les mixins dans chaque vue
- **Performance** : Limiter les requêtes avec `select_related`
- **Sécurité** : Valider toutes les entrées utilisateur

### **Conventions**
- **Nommage** : snake_case pour variables, CamelCase pour classes
- **Templates** : Organisés par app dans `templates/app/`
- **URL** : Namespace par app (`app_name='lavage_meuble'`)
- **Git** : Commits descriptifs en français

## 🎯 Prochaines améliorations

### **Roadmap**
- 📱 **Application mobile** : React Native ou Flutter
- 🔔 **Notifications** : SMS/Email pour statuts
- 🤖 **Automatisation** : Statistiques automatiques
- 🌐 **Multi-agences** : Gestion multi-sites
- 💳 **Paiement en ligne** : Intégration Stripe/PayPal

## 👤 Contact et Support

### **Équipe de développement**
- **Développement backend** : Services, repositories, API
- **Développement frontend** : Templates, JavaScript, CSS
- **Base de données** : Models, migrations, optimisation
- **Déploiement** : Configuration, monitoring, sécurité

### **Documentation**
- **Code source** : Commentaires détaillés dans les fonctions clés
- **API** : Documentation des endpoints REST
- **Base de données** : Schéma des modèles et relations
- **Déploiement** : Guide d'installation et configuration

---

## 🏁 Conclusion

CleanIT est une solution complète et professionnelle pour la gestion de services de nettoyage. Le module **Dépôt Magasin** récemment développé offre une expérience utilisateur optimale avec calcul automatique, validation robuste et génération PDF.

Le projet suit les meilleures pratiques Django avec une architecture propre, des tests et une documentation complète.

**Prêt pour la production !** 🚀

---

*Document généré le 1 avril 2026 pour faciliter la compréhension du projet CleanIT*
