from django.db import models


class Pays(models.Model):
    nom = models.CharField(max_length=100)
    tva = models.FloatField()
    tarif_electrique = models.FloatField()
    salaire_minimum = models.FloatField()

    def __str__(self):
        return self.nom

    def json(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "tva": self.tva,
            "tarif_electrique": self.tarif_electrique,
            "salaire_minimum": self.salaire_minimum,
        }

    def json_extended(self):
        return self.json()


class Ville(models.Model):
    nom = models.CharField(max_length=100)
    pays = models.ForeignKey(
        Pays,
        on_delete=models.PROTECT,
    )
    prix_m2 = models.FloatField()
    taxe_immobiliere = models.FloatField()

    def __str__(self):
        return self.nom

    def costs(self):
        return sum(lieu.costs() for lieu in self.lieu_set.all())

    def json(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "pays": self.pays.pk,
            "prix_m2": self.prix_m2,
            "taxe_immobiliere": self.taxe_immobiliere,
        }

    def json_extended(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "pays": self.pays.json_extended(),
            "prix_m2": self.prix_m2,
            "taxe_immobiliere": self.taxe_immobiliere,
        }


class Machine(models.Model):
    nom = models.CharField(max_length=100)
    prix = models.FloatField()
    duree_de_vie = models.FloatField()
    cout_maintenance = models.FloatField()
    superficie = models.FloatField()

    def __str__(self):
        return self.nom

    def costs(self):
        return self.prix + self.cout_maintenance

    def json(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "prix": self.prix,
            "duree_de_vie": self.duree_de_vie,
            "cout_maintenance": self.cout_maintenance,
            "superficie": self.superficie,
        }

    def json_extended(self):
        return self.json()


class QuantiteMachine(models.Model):
    nombre = models.IntegerField()
    machine = models.ForeignKey(
        Machine,
        on_delete=models.PROTECT,
    )

    def __str__(self):
        return f"{self.nombre} x {self.machine}"

    def costs(self):
        return self.nombre * self.machine.costs()

    def json(self):
        return {
            "id": self.pk,
            "nombre": self.nombre,
            "machine": self.machine.pk,
        }

    def json_extended(self):
        return {
            "id": self.pk,
            "nombre": self.nombre,
            "machine": self.machine.json_extended(),
        }


class Lieu(models.Model):
    nom = models.CharField(max_length=100)
    ville = models.ForeignKey(
        Ville,
        on_delete=models.PROTECT,
    )
    superficie = models.IntegerField()
    quantite_machines = models.ManyToManyField(QuantiteMachine)
    consommation_electrique = models.IntegerField()

    def __str__(self):
        return self.nom

    def costs(self):
        return (
            self.superficie * (self.ville.prix_m2 + self.ville.taxe_immobiliere)
            + self.consommation_electrique * self.ville.pays.tarif_electrique
            + sum(qm.costs() for qm in self.quantite_machines.all())
        )

    def json(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "ville": self.ville.pk,
            "superficie": self.superficie,
            "quantite_machines": list(
                self.quantite_machines.values_list("pk", flat=True)
            ),
            "consommation_electrique": self.consommation_electrique,
        }

    def json_extended(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "ville": self.ville.json_extended(),
            "superficie": self.superficie,
            "quantite_machines": [
                qm.json_extended() for qm in self.quantite_machines.all()
            ],
            "consommation_electrique": self.consommation_electrique,
        }


class Transport(models.Model):
    nombre_palettes = models.IntegerField()
    cout = models.IntegerField()
    delai = models.IntegerField()

    depart = models.ForeignKey(
        Lieu,
        on_delete=models.PROTECT,
        related_name="transports_depart",
    )
    arrivee = models.ForeignKey(
        Lieu,
        on_delete=models.PROTECT,
        related_name="transports_arrivee",
    )

    def __str__(self):
        return f"{self.depart} -> {self.arrivee}"

    def costs(self):
        return self.cout * self.nombre_palettes

    def json(self):
        return {
            "id": self.pk,
            "nombre_palettes": self.nombre_palettes,
            "cout": self.cout,
            "delai": self.delai,
            "depart": self.depart.pk,
            "arrivee": self.arrivee.pk,
        }

    def json_extended(self):
        return {
            "id": self.pk,
            "nombre_palettes": self.nombre_palettes,
            "cout": self.cout,
            "delai": self.delai,
            "depart": self.depart.json_extended(),
            "arrivee": self.arrivee.json_extended(),
        }


class Operation(models.Model):
    nom = models.CharField(max_length=100)
    operation_suivante = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        blank=True,
        null=True,
    )
    cout = models.IntegerField()
    machine = models.ForeignKey(
        Machine,
        on_delete=models.PROTECT,
    )
    quantite_produits = models.ForeignKey(
        "QuantiteProduit",
        on_delete=models.PROTECT,
        blank=True,
        null=True,
    )
    heures_de_travail = models.IntegerField()
    consommation_electrique = models.IntegerField()

    def __str__(self):
        return str(self.nom)

    def costs(self):
        return self.cout + self.heures_de_travail * self.consommation_electrique

    def json(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "operation_suivante": self.operation_suivante_id,
            "cout": self.cout,
            "machine": self.machine.pk,
            "quantite_produits": self.quantite_produits_id,
            "heures_de_travail": self.heures_de_travail,
            "consommation_electrique": self.consommation_electrique,
        }

    def json_extended(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "operation_suivante": (
                self.operation_suivante.json_extended()
                if self.operation_suivante
                else None
            ),
            "cout": self.cout,
            "machine": self.machine.json_extended(),
            "quantite_produits": (
                self.quantite_produits.json()
                if self.quantite_produits
                else None
            ),
            "heures_de_travail": self.heures_de_travail,
            "consommation_electrique": self.consommation_electrique,
        }


class Produit(models.Model):
    nom = models.CharField(max_length=100)
    prix_de_vente = models.IntegerField()
    duree_de_vie = models.IntegerField()
    nombre_par_palette = models.IntegerField()
    operations = models.ManyToManyField(Operation)

    def __str__(self):
        return str(self.nom)

    def costs(self):
        return sum(operation.costs() for operation in self.operations.all())

    def json(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "prix_de_vente": self.prix_de_vente,
            "duree_de_vie": self.duree_de_vie,
            "nombre_par_palette": self.nombre_par_palette,
            "operations": list(
                self.operations.values_list("pk", flat=True)
            ),
        }

    def json_extended(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "prix_de_vente": self.prix_de_vente,
            "duree_de_vie": self.duree_de_vie,
            "nombre_par_palette": self.nombre_par_palette,
            "operations": [op.json_extended() for op in self.operations.all()],
        }


class QuantiteProduit(models.Model):
    nombre = models.IntegerField()
    produit = models.ForeignKey(
        Produit,
        on_delete=models.PROTECT,
    )

    def __str__(self):
        return f"{self.produit} x {self.nombre}"

    def costs(self):
        return self.nombre * self.produit.costs()

    def json(self):
        return {
            "id": self.pk,
            "nombre": self.nombre,
            "produit": self.produit.pk,
        }

    def json_extended(self):
        return {
            "id": self.pk,
            "nombre": self.nombre,
            "produit": self.produit.json_extended(),
        }


class Stock(models.Model):
    quantite_produits = models.ManyToManyField(QuantiteProduit)
    palettes_max = models.IntegerField()

    def __str__(self):
        return f"Stock {self.pk}"

    def costs(self):
        return sum(qp.costs() for qp in self.quantite_produits.all())

    def json(self):
        return {
            "id": self.pk,
            "quantite_produits": list(
                self.quantite_produits.values_list("pk", flat=True)
            ),
            "palettes_max": self.palettes_max,
        }

    def json_extended(self):
        return {
            "id": self.pk,
            "quantite_produits": [
                qp.json_extended() for qp in self.quantite_produits.all()
            ],
            "palettes_max": self.palettes_max,
        }


class PointDeVente(models.Model):
    nom = models.CharField(max_length=100)
    lieu = models.ForeignKey(
        Lieu,
        on_delete=models.PROTECT,
    )
    heures_de_travail = models.IntegerField()
    stock = models.ForeignKey(
        Stock,
        on_delete=models.PROTECT,
    )

    def __str__(self):
        return self.nom

    def costs(self):
        return self.lieu.costs() + self.stock.costs()

    def json(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "lieu": self.lieu.pk,
            "heures_de_travail": self.heures_de_travail,
            "stock": self.stock.pk,
        }

    def json_extended(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "lieu": self.lieu.json_extended(),
            "heures_de_travail": self.heures_de_travail,
            "stock": self.stock.json_extended(),
        }


class Facture(models.Model):
    quantite_produits = models.ManyToManyField(QuantiteProduit)
    reduction = models.IntegerField()
    point_de_vente = models.ForeignKey(
        PointDeVente,
        on_delete=models.PROTECT,
    )
    client = models.CharField(max_length=100)

    def __str__(self):
        return f"Facture {self.pk} - {self.client}"

    def costs(self):
        return sum(qp.costs() for qp in self.quantite_produits.all()) - self.reduction

    def json(self):
        return {
            "id": self.pk,
            "quantite_produits": list(
                self.quantite_produits.values_list("pk", flat=True)
            ),
            "reduction": self.reduction,
            "point_de_vente": self.point_de_vente.pk,
            "client": self.client,
        }

    def json_extended(self):
        return {
            "id": self.pk,
            "quantite_produits": [
                qp.json_extended() for qp in self.quantite_produits.all()
            ],
            "reduction": self.reduction,
            "point_de_vente": self.point_de_vente.json_extended(),
            "client": self.client,
        }


class PrixProduit(models.Model):
    prix_achat = models.IntegerField()
    produit = models.ForeignKey(
        Produit,
        on_delete=models.PROTECT,
    )

    def __str__(self):
        return f"{self.produit} - {self.prix_achat}"

    def costs(self):
        return self.prix_achat

    def json(self):
        return {
            "id": self.pk,
            "prix_achat": self.prix_achat,
            "produit": self.produit.pk,
        }

    def json_extended(self):
        return {
            "id": self.pk,
            "prix_achat": self.prix_achat,
            "produit": self.produit.json_extended(),
        }


class Fournisseur(models.Model):
    nom = models.CharField(max_length=100)
    prix_produits = models.ManyToManyField(PrixProduit)

    def __str__(self):
        return self.nom

    def costs(self):
        return sum(pp.costs() for pp in self.prix_produits.all())

    def json(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "prix_produits": list(
                self.prix_produits.values_list("pk", flat=True)
            ),
        }

    def json_extended(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "prix_produits": [
                pp.json_extended() for pp in self.prix_produits.all()
            ],
        }