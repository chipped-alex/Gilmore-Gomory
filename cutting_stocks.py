import gurobipy as gp
import csv

L = 8       #stock length
l = [4,3,2] #object size
d = [5,4,8] #object demand

"""Problem Initialization"""
cutting_patterns = {
    1 : [1,0,0],
    2 : [0,1,0],
    3 : [0,0,1],
}

with open("output.csv", "w", newline="") as file:
    x_value = []
    y_value = []
    z_value = []
    writer = csv.writer(file)
    writer.writerow(["z", "x", "y"])  # Header (optional)

pi_star = -10

with gp.Env() as env:
    while pi_star < 0:
        with gp.Model(env=env) as RMP:
            var_x = RMP.addVars(cutting_patterns, name="x")

            for i in range(len(d)):
                pattern_constraint = gp.LinExpr()
                for j, pattern in cutting_patterns.items():
                    pattern_constraint += var_x[j] * pattern[i]
                RMP.addConstr(pattern_constraint >= d[i], name="pattern_" + str(i))

            RMP.setObjective(gp.quicksum(var_x[j] for j in cutting_patterns), gp.GRB.MINIMIZE)
            RMP.optimize()

            x_value = []
            for v in RMP.getVars():
                x_value.append(v.X)

            z_value = sum(x_value)

            lambda_star = []
            for i in RMP.getConstrs():
                lambda_star.append(i.Pi)

        with gp.Model(env=env) as PPr:
            var_y = PPr.addVars(range(1,len(lambda_star)+1), name="y", vtype=gp.GRB.INTEGER)

            Pricing_constraint = gp.LinExpr()
            i = 1
            for j in l:
                Pricing_constraint += var_y[i] * j
                i += 1

            PPr.addConstr(Pricing_constraint <= L, name="price_constraint")

            pr_fo = gp.LinExpr()
            i = 1
            for j in lambda_star:
                pr_fo += var_y[i]*j
                i += 1

            PPr.setObjective(pr_fo, gp.GRB.MAXIMIZE)
            PPr.optimize()
            pi_star = 1 - PPr.objVal

            """cutting patterns update"""
            y_value = []
            for v in PPr.getVars():
                y_value.append(v.X)

            if pi_star < 0:
                cutting_patterns[len(cutting_patterns) + 1] = y_value

            with open("output.csv", "a", newline="") as file:
                writer = csv.writer(file)
                writer.writerow([z_value,x_value,y_value])

with open('cuts.csv', 'w', newline='') as file:
    writer = csv.DictWriter(file, fieldnames=cutting_patterns.keys())
    writer.writeheader()
    writer.writerow(cutting_patterns)