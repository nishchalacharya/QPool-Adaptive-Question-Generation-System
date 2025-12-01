# src/combinator.py
import itertools


def generate_combinations_of_data(variable_dict):
    """Generate all possible combinations of variable values."""
    keys, values = zip(*variable_dict.items())
    return [dict(zip(keys, combo)) for combo in itertools.product(*values)]
