import csv
import itertools
import sys

PROBS = {

    # Unconditional probabilities for having gene
    "gene": {
        2: 0.01,
        1: 0.03,
        0: 0.96
    },

    "trait": {

        # Probability of trait given two copies of gene
        2: {
            True: 0.65,
            False: 0.35
        },

        # Probability of trait given one copy of gene
        1: {
            True: 0.56,
            False: 0.44
        },

        # Probability of trait given no gene
        0: {
            True: 0.01,
            False: 0.99
        }
    },

    # Mutation probability
    "mutation": 0.01
}


def main():

    # Check for proper usage
    if len(sys.argv) != 2:
        sys.exit("Usage: python heredity.py data.csv")
    people = load_data(sys.argv[1])

    # Keep track of gene and trait probabilities for each person
    probabilities = {
        person: {
            "gene": {
                2: 0,
                1: 0,
                0: 0
            },
            "trait": {
                True: 0,
                False: 0
            }
        }
        for person in people
    }

    # Loop over all sets of people who might have the trait
    names = set(people)
    for have_trait in powerset(names):

        # Check if current set of people violates known information
        fails_evidence = any(
            (people[person]["trait"] is not None and
             people[person]["trait"] != (person in have_trait))
            for person in names
        )
        if fails_evidence:
            continue

        # Loop over all sets of people who might have the gene
        for one_gene in powerset(names):
            for two_genes in powerset(names - one_gene):

                # Update probabilities with new joint probability
                p = joint_probability(people, one_gene, two_genes, have_trait)
                update(probabilities, one_gene, two_genes, have_trait, p)

    # Ensure probabilities sum to 1
    normalize(probabilities)

    # Print results
    for person in people:
        print(f"{person}:")
        for field in probabilities[person]:
            print(f"  {field.capitalize()}:")
            for value in probabilities[person][field]:
                p = probabilities[person][field][value]
                print(f"    {value}: {p:.4f}")


def load_data(filename):
    """
    Load gene and trait data from a file into a dictionary.
    File assumed to be a CSV containing fields name, mother, father, trait.
    mother, father must both be blank, or both be valid names in the CSV.
    trait should be 0 or 1 if trait is known, blank otherwise.
    """
    data = dict()
    with open(filename) as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row["name"]
            data[name] = {
                "name": name,
                "mother": row["mother"] or None,
                "father": row["father"] or None,
                "trait": (True if row["trait"] == "1" else
                          False if row["trait"] == "0" else None)
            }
    return data


def powerset(s):
    """
    Return a list of all possible subsets of set s.
    """
    s = list(s)
    return [
        set(s) for s in itertools.chain.from_iterable(
            itertools.combinations(s, r) for r in range(len(s) + 1)
        )
    ]


def joint_probability(people, one_gene, two_genes, have_trait):
    """
    Compute and return a joint probability.

    The probability returned should be the probability that
        * everyone in set `one_gene` has one copy of the gene, and
        * everyone in set `two_genes` has two copies of the gene, and
        * everyone not in `one_gene` or `two_gene` does not have the gene, and
        * everyone in set `have_trait` has the trait, and
        * everyone not in set` have_trait` does not have the trait.
    """
    world_chance = 0
    for person in people:
        if person in one_gene:
            if people[person]["mother"] == None:
                gene_chance = PROBS["gene"][1]
            else:
                give_chances = {
                    "mother" : [0,0],
                    "father" : [0,0],
                }
                for parent in ["mother", "father"]:
                    if people[person][parent] in one_gene:
                        give_chances[parent][0] = 0.5
                        give_chances[parent][1] = 0.5
                    elif people[person]["mother"] in two_genes:
                        give_chances[parent][0] = 1 - PROBS["mutation"]
                        give_chances[parent][1] = PROBS["mutation"]
                    else:
                        give_chances[parent][0] = PROBS["mutation"]
                        give_chances[parent][1] = 1 - PROBS["mutation"]

                #This is equal to the chance the mother passes on the gene but the father dosent multiplied by vice versa
                gene_chance = give_chances["mother"][0] * give_chances["father"][1] + give_chances["mother"][1] * give_chances["father"][0]
            trait_chance = PROBS["trait"][1][person in have_trait]
        elif person in two_genes:
            if people[person]["mother"] == None:
                gene_chance = PROBS["gene"][2]
            else:
                give_chances = {
                    "mother" : 0,
                    "father" : 0,
                }
                for parent in ["mother", "father"]:
                    if people[person][parent] in one_gene:
                        give_chances[parent] = 0.5
                    elif people[person]["mother"] in two_genes:
                        give_chances[parent] = 1 - PROBS["mutation"]
                    else:
                        give_chances[parent] = PROBS["mutation"]
                gene_chance = give_chances["mother"] * give_chances["father"]
            trait_chance = PROBS["trait"][2][person in have_trait]
        else:
            if people[person]["mother"] == None:
                gene_chance = PROBS["gene"][0]
            else:
                give_chances = {
                    "mother" : 0,
                    "father" : 0,
                }
                for parent in ["mother", "father"]:
                    if people[person][parent] in one_gene:
                        give_chances[parent] = 0.5
                    elif people[person]["mother"] in two_genes:
                        give_chances[parent] = PROBS["mutation"]
                    else:
                        give_chances[parent] = 1 - PROBS["mutation"]
                gene_chance = give_chances["mother"] * give_chances["father"]
            trait_chance = PROBS["trait"][0][person in have_trait]
        total_chance = gene_chance * trait_chance
        if world_chance == 0:
            world_chance = total_chance
        else:
            world_chance *= total_chance
    return world_chance


def update(probabilities, one_gene, two_genes, have_trait, p):
    """
    Add to `probabilities` a new joint probability `p`.
    Each person should have their "gene" and "trait" distributions updated.
    Which value for each distribution is updated depends on whether
    the person is in `have_gene` and `have_trait`, respectively.
    """
    for person in probabilities:
        #Update gene probabilities
        if person in one_gene:
            probabilities[person]["gene"][1] += p
        elif person in two_genes:
            probabilities[person]["gene"][2] += p
        else:
            probabilities[person]["gene"][0] += p

        #Update trait probabilities
        probabilities[person]["trait"][person in have_trait] += p


def normalize(probabilities):
    """
    Update `probabilities` such that each probability distribution
    is normalized (i.e., sums to 1, with relative proportions the same).
    """
    for person in probabilities:
        #Normalize gene probabilities
        gene_index = 0
        gene_total = 0
        #Calculate Gene totals
        while True:
            if gene_index == 3:
                break
            gene_total += probabilities[person]["gene"][gene_index]
            gene_index +=1

        gene_index = 0
        #Make the gene probabilities add to one
        while True:
            if gene_index == 3:
                break
            probabilities[person]["gene"][gene_index] /= gene_total 
            gene_index += 1


        #Normalize trait probabilities
        trait = 0
        trait_total = 0
        #Calculate trait toal
        while True:
            if trait == 2:
                break
            trait_total += probabilities[person]["trait"][trait]
            trait += 1

        trait = 0
        #make trait probabilities add to one
        while True:
            if trait == 2:
                break
            probabilities[person]["trait"][trait] /= trait_total
            trait += 1


if __name__ == "__main__":
    main()
