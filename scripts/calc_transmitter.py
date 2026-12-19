"""Engineering calculation and cross-check script for HF SSB transmitter (6–9 MHz, 30 W, J3E)."""
import math


def main():
    # Nominal design specifications
    P_ant = 30.0
    f_min, f_max = 6.0e6, 9.0e6
    f_mid = 7.5e6
    Z0 = 50.0
    QL = 100.0
    Ra = 1700.0
    Xa_edge = 60.0  # -j60 Ом на 6 МГц, +j60 Ом на 9 МГц

    # 1. Эквивалент антенны (последовательный RLC)
    w_min, w_max = 2 * math.pi * f_min, 2 * math.pi * f_max
    La = Xa_edge / (w_max - w_min)
    Ca = 1.0 / (w_min * w_max * La)
    fp_ant = math.sqrt(f_min * f_max)
    print(f"[Эквивалент антенны] Ra={Ra} Ом, La={La*1e6:.6f} мкГн, Ca={Ca*1e12:.6f} пФ, fp={fp_ant/1e6:.6f} МГц")

    # 2. АнСУ (СЦ-1 при Ra > Z0, Q_L = 100)
    print("\n[АнСУ СЦ-1]")
    for f in (f_min, f_mid, f_max):
        w = 2 * math.pi * f
        Xa = w * La - 1.0 / (w * Ca)
        Ga = Ra / (Ra**2 + Xa**2)
        Ba = -Xa / (Ra**2 + Xa**2)
        B = (1.0 / QL + math.sqrt(1.0 / QL**2 + 4 * Z0 * Ga * (1 - Z0 * Ga))) / (2 * Z0)
        X1 = B / (Ga**2 + B**2)
        r_su = X1 / QL
        L_su = X1 / w
        C_su = (B - Ba) / w
        eta_su = (Z0 - r_su) / Z0
        print(f"  f={f/1e6:4.1f} МГц: Lсу={L_su*1e6:.6f} мкГн, Cсу={C_su*1e12:.6f} пФ, rсу={r_su:.4f} Ом, КПД={eta_su*100:.2f}%")

    # 3. Фидер (РК 50-4-11, eta_f(9 МГц) = 0.95)
    a_9 = -math.log(0.95) / 2.0
    alpha_9_db = 0.11 * math.sqrt(9.0 / 100.0)
    l_m = (-10 * math.log10(0.95)) / alpha_9_db
    print(f"\n[Фидер РК 50-4-11] длина l={l_m:.2f} м (при alpha(100МГц)=0.11 дБ/м)")
    for f in (f_min, f_mid, f_max):
        a_f = a_9 * math.sqrt(f / f_max)
        k_f = math.exp(-a_f)
        Rf1 = Z0 * (1 - k_f) / (1 + k_f)
        Rfp = 2 * Z0 * k_f / (1 - k_f**2)
        print(f"  f={f/1e6:4.1f} МГц: Rф1=Rф2={Rf1:.4f} Ом, Rфп={Rfp:.2f} Ом, КПД={k_f**2*100:.3f}%")

    # 4. ФНЧ Чебышева 1-го рода (n=9, fp=9.2 МГц, Ap=0.1 дБ, 50 Ом)
    n, fp_lpf, Ap = 9, 9.2e6, 0.1
    eps = math.sqrt(10**(Ap / 10.0) - 1)
    gamma = math.sinh(math.asinh(1.0 / eps) / n)
    a_k = [math.sin((2 * k - 1) * math.pi / (2 * n)) for k in range(1, n + 1)]
    b_k = [gamma**2 + math.sin(k * math.pi / n)**2 for k in range(1, n + 1)]
    g = [2 * a_k[0] / gamma]
    for k in range(1, n):
        g.append(4 * a_k[k - 1] * a_k[k] / (b_k[k - 1] * g[k - 1]))
    wp = 2 * math.pi * fp_lpf
    print(f"\n[ФНЧ Чебышева n={n}, fp={fp_lpf/1e6} МГц, Ap={Ap} дБ]")
    for idx, gk in enumerate(g, 1):
        if idx % 2 == 1:
            print(f"  C{idx} = {gk / (Z0 * wp) * 1e12:.2f} пФ")
        else:
            L_v = Z0 * gk / wp
            r_v = w_max * L_v / QL
            print(f"  L{idx} = {L_v*1e6:.4f} мкГн, r{idx}(9МГц, Q=100) = {r_v:.4f} Ом")

    # 5. ОУМ (IRF520, E0=32 В, Pвых=42 Вт, f0=9 МГц)
    E0, S_gr, S, Ec0, P_out = 32.0, 2.5, 2.7, 3.8, 42.0
    xi = 0.5 + 0.5 * math.sqrt(1.0 - (8.0 * P_out) / (0.5 * S_gr * E0**2))
    U_out = xi * E0
    iD_max = S_gr * E0 * (1.0 - xi)
    ID1, ID0 = 0.5 * iD_max, iD_max / math.pi
    Re1 = U_out / ID1
    P0 = E0 * ID0
    print(f"\n[ОУМ IRF520] E0={E0} В, Pвых={P_out} Вт, xi={xi:.4f}, Uвых={U_out:.2f} В")
    print(f"  iDmax={iD_max:.3f} А, ID1={ID1:.3f} А, ID0={ID0:.3f} А, Rэ1={Re1:.2f} Ом")
    print(f"  P0={P0:.2f} Вт, Pрасс={P0-P_out:.2f} Вт, КПД={P_out/P0*100:.2f}%, uDSmax={E0+U_out:.2f} В")
    q_out = math.sqrt(Z0 / Re1 - 1.0)
    print(f"  Вых. Г-звено (9 МГц): Lвых_согл={q_out*Re1/w_max*1e6:.4f} мкГн, Cвых_согл={q_out/(Z0*w_max)*1e12:.2f} пФ")


if __name__ == "__main__":
    main()
