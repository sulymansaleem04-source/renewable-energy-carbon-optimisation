import numpy as np
from scipy.optimize import linprog

c = np.array([100.0, 60.0])
A_ub = np.array([[-1.0, -1.0], [0.0, 0.5]])
b_ub = np.array([-100.0, 25.0])
res = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=[(0, None)] * 2, method="highs")

assert abs(res.fun - 8000) < 1e-6
assert abs(res.x[0] - 50) < 1e-6 and abs(res.x[1] - 50) < 1e-6
assert abs(-res.ineqlin.marginals[1] - 80) < 1e-6
print("Hand example passed")
