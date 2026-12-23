from hair import *
@style("wavy")
def wavy(H, q):
    ln = hairline(); lo = hairline(burn=.12, ear=.10, back=.02); H.meta["noears"] = 1
    H.cap(ln, lambda t, ph: .040, body=lambda t: lerp(ln(t), lo(t), smooth(.80, 1.05, abs(wrap(t)))))
    H.curtain(lambda t: -.20, .046)
    for sd in (1, -1):
        for i in range(14):
            k = i / 13; P = H.over(H.parting(.15 * (1 - k), lerp(.262, -.17, k)), (sd * lerp(1.03, 3.2, k), .60), .006)
            H.card(H.drop(P, -.20, .055, curl=.035), .12, "wavy", 1.0)
    H.edge(ln, lambda t: (.6, .25, -.1), a=.74, n=24)
