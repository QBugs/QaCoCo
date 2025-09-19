import pandas as pd

from qacoco.constants import PATTERN_CREG_INSTRUMENT

def convert_counts_to_dataframe(result, counts):
    # Get cregs
    assert len(result.results) == 1
    cregs = result.results[0].header['creg_sizes']
    print("Cregs: %s", cregs)
    # Flatten cregs into column names
    cregs = [name for name, count in cregs for _ in range(count)]
    # Create empty dataframe with cregs' names
    df = pd.DataFrame(columns=cregs)

    # Turn counts into rows
    for key in counts:
        # Remove any white/blank space
        row = key.replace(' ', '')
        # Distribute counts across the columns
        row = list(row)
        # Revert it, as the qregs are measured in opposite order
        row = row[::-1]
        # Append counts
        df.loc[len(df)] = row

    # Remove any column that corresponds to the cregs added by the instrumentation
    df = df.drop(df.filter(regex=PATTERN_CREG_INSTRUMENT).columns, axis=1)

    # Remove duplicated columns
    df = df.drop_duplicates()

    # Sort dataframe to assure the same order of rows and reset index
    df = df.iloc[df.apply(tuple, axis=1).sort_values().index].reset_index(drop=True)

    return(df)
