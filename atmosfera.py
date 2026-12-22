import math


T0 = 288.15        
P0 = 101325.0      
RHO0 = 1.225      
R = 287.05287      
MU = 0.4 / 1.4     
FT = 0.3048       
KT = 0.514444     

def atmosfera(h_m):
    if h_m <= 11000:
        T = T0 - 0.0065 * h_m
        p = P0 * (T / T0) ** 5.25588
    else:
        T = 216.65
        p = 22632.06 * math.exp(-9.80665 * (h_m - 11000) / (R * T))
    return p, p / (R * T), T

def ias_a_tas(ias_kt, altitud_ft):
    vcas = ias_kt * KT
    p, rho, T = atmosfera(altitud_ft * FT)
    t1 = 1 + (MU / 2) * (RHO0 / P0) * vcas ** 2
    t2 = t1 ** (1 / MU) - 1
    t3 = 1 + (P0 / p) * t2
    t4 = t3 ** MU - 1
    t5 = (2 / MU) * (p / rho) * t4
    return math.sqrt(t5) / KT

if __name__ == "__main__":
    print(round(ias_a_tas(250, 10000)))
    print(round(ias_a_tas(160, 2000)))
    print(round(ias_a_tas(280, 35000)))
    print(round(ias_a_tas(150, 0)))