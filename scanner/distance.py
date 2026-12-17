import math

def estimate_distance(level):

    return round(math.pow(10, (-40 - level) / 20), 2)
