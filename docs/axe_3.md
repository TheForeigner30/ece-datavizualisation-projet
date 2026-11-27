# Axe 3 — Confiance, vérification et traçabilité

## Conclusion

Dans la population France 2026, 48,7 % des 487 répondants à **AITrust** déclarent faire confiance lorsque la sortie est facilement vérifiable. Parmi les 447 répondants à **AIWorkNext**, 74,7 % déclarent exécuter localement la réponse et 9,6 % l'utiliser telle quelle. L'attribution des sources est importante ou très importante pour 79,8 % des 534 répondants à **KnowledgeSourceAI**. Ces résultats décrivent des déclarations et ne mesurent pas la fiabilité réelle.

## Variables et formules

`AITrust` est à choix unique. `AIWorkNext` est multiple : chaque numérateur compte les répondants distincts ayant coché l'action et le dénominateur est le nombre de répondants valides à la question. `KnowledgeSourceAI` est ordonnée. Les groupes de moins de 30 réponses valides sont masqués.

## Résultats par zone

| Zone | AITrust vérifiable | n | Exécution locale | n | Sources importantes | n |
|---|---:|---:|---:|---:|---:|---:|
| France | 48,7 % | 487 | 74,7 % | 447 | 79,8 % | 534 |
| Europe de l'Ouest | 49,7 % | 3 808 | 75,2 % | 3 503 | 79,4 % | 3 933 |
| Monde | 48,0 % | 14 304 | 76,5 % | 13 162 | 78,7 % | 13 945 |

## Preuves, limites et recommandations

Constat : la vérifiabilité est la condition de confiance la plus déclarée. Motif : la réponse correspond à 48,7 % en France. Hypothèse : les profils déclarant cette condition pourraient contrôler davantage leurs réponses ; le croisement AITrust × AIWorkNext est descriptif et ne confirme aucune causalité. Recommandation : un pilote interne à risque gradué doit mesurer défauts détectés, temps de vérification et qualité du code, mesures absentes de l'enquête.

Les données sont transversales, déclaratives et non probabilistes. Les réponses multiples ne sont pas additives et les petits groupes sont masqués comme garde-fou, sans garantie de représentativité.

## Validation de la heatmap

La comparaison porte sur les répondants AITrust qui choisissent « I trust it when I can easily verify the output » et sur les autres répondants AITrust ayant aussi répondu à AIWorkNext. Les effectifs et dénominateurs sont distincts par zone : France 223 contre 224, Europe de l'Ouest 1 741 contre 1 756, Monde 6 315 contre 6 820.

| Zone | Pratique | Vérification facile | Autres profils | Écart |
|---|---|---:|---:|---:|
| France | Exécuter localement | 172/223 = 77,1 % | 162/224 = 72,3 % | +4,8 points |
| France | Comparer au contexte du code | 152/223 = 68,2 % | 126/224 = 56,2 % | +11,9 points |
| France | Inspecter tests/sécurité | 127/223 = 57,0 % | 114/224 = 50,9 % | +6,1 points |
| Europe de l'Ouest | Exécuter localement | 1 358/1 741 = 78,0 % | 1 271/1 756 = 72,4 % | +5,6 points |
| Monde | Comparer au contexte du code | 4 281/6 315 = 67,8 % | 4 117/6 820 = 60,4 % | +7,5 points |
| Monde | Utiliser telle quelle | 398/6 315 = 6,3 % | 860/6 820 = 12,6 % | −6,3 points |

Le motif est cohérent : le groupe conditionnant sa confiance à la vérification déclare davantage d'exécution locale, de comparaison au contexte et, en France, d'inspection sécurité. L'écart « Use as-is » s'inverse en Europe et dans le Monde. L'hypothèse descriptive est donc **soutenue mais nuancée**. Les écarts ne prouvent pas une causalité : les groupes peuvent différer par rôle, expérience ou exposition aux outils.

### Brief analytique

La confiance déclarée envers les assistants de code est d'abord conditionnelle à la possibilité de vérifier la sortie. En France, 223 répondants AITrust ayant aussi répondu à AIWorkNext se placent dans ce groupe, contre 224 dans les autres profils. Ils déclarent plus souvent exécuter localement la réponse (77,1 %, contre 72,3 %, +4,8 points), comparer le résultat au contexte du code (68,2 %, contre 56,2 %, +11,9 points) et inspecter les tests ou implications de sécurité (57,0 %, contre 50,9 %, +6,1 points). Le même motif apparaît en Europe de l'Ouest et dans le Monde pour l'exécution locale et la comparaison au contexte. En revanche, l'utilisation telle quelle est moins fréquente dans le groupe « vérifiable » mondial (6,3 %, contre 12,6 %).

Ces résultats répondent à la question métier de façon opérationnelle : une ESN peut encadrer le déploiement avec des contrôles adaptés au risque, en combinant exécution locale, tests, revue du contexte et documentation des sources. L'attribution des sources est importante ou très importante pour 79,8 % des répondants français à KnowledgeSourceAI, ce qui soutient une exigence de traçabilité dans les workflows. L'enquête reste transversale, déclarative et non probabiliste ; les écarts sont des associations descriptives et ne mesurent ni la fiabilité du modèle ni la qualité du code. Un pilote interne devra mesurer séparément les défauts détectés, le temps de vérification et la qualité produite. Ces mesures seront nouvelles et ne devront pas être présentées comme des résultats de l'enquête.

### Trois figures pour la soutenance

1. Distribution AITrust par expérience.
2. Classement AIWorkNext, avec « Use as-is » mis en évidence.
3. Heatmap AITrust × AIWorkNext avec dénominateur par ligne.

## Améliorations visuelles P06

Les quatre figures utilisent désormais des libellés français courts, des pourcentages à une décimale, des effectifs dans les libellés ou infobulles et des hauteurs adaptées au nombre de groupes. La heatmap emploie une échelle fixe 0–100 % et des annotations directement dans les cellules. Une comparaison ciblée ajoute les écarts entre le groupe « confiance si vérifiable » et les autres profils sur quatre pratiques, avec masquage indépendant sous 30 répondants. Les interprétations et décisions métier suivent la population filtrée et rappellent le caractère descriptif des associations.
