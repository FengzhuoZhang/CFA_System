OVERRIDES = {
    'c4_p001_i1.png': r'''\textbf{Put-call parity:}
\[c_0+\frac{X}{(1+R_f)^T}=S_0+p_0.\]
The left side is a fiduciary call (call option and a bond); the right side is a protective put (underlying stock and put option). The options must be European style with the same strike and expiration.
\textbf{Put-call-forward parity:}
\[\frac{F_0(T)}{(1+R_f)^T}+p_0=c_0+\frac{X}{(1+R_f)^T}.\]''',
    'c4_p008_i1.png': r'''\begin{align*}
\text{Maximum gain}&=X_H-X_L-(C_L-C_H),\\
\text{Maximum loss}&=C_H-C_L,\\
\text{Breakeven price}&=X_L+C_L-C_H.
\end{align*}''',
    'c4_p009_i1.png': r'''\begin{align*}
\text{Maximum gain}&=C_L-C_H,\\
\text{Maximum loss}&=C_L-C_H+X_L-X_H,\\
\text{Breakeven price}&=X_L+C_L-C_H.
\end{align*}''',
    'c4_p015_i1.png': r'''\[\text{Short risk reversal}=\text{long put at }X_{\rm low}+\text{short call at }X_{\rm high}.\]''',
    'c4_p015_i2.png': r'''\[\text{Long risk reversal}=\text{short put at }X_{\rm low}+\text{long call at }X_{\rm high}.\]''',
    'c4_p019_i3.png': r'''\[\sigma_{\rm annual}=\sigma_{\rm month}\sqrt{\frac{252}{21}}.\]''',
    'c4_p024_i1.png': r'''\begin{align*}
D_{\text{fixed receiver}}&=D_{\text{fixed}}-D_{\text{floating}}>0,\\
D_{\text{fixed payer}}&=D_{\text{floating}}-D_{\text{fixed}}<0.
\end{align*}''',
    'c4_p025_i1.png': r'''\[N_s=\frac{\mathrm{MDUR}_T-\mathrm{MDUR}_p}{\mathrm{MDUR}_s}\times\mathrm{MV}_p.\]''',
    'c4_p029_i2.png': r'''\[\mathrm{BPV}_F=\mathrm{MDUR}_F\times\mathrm{Price}_F\times0.01\%.\]''',
    'c4_p030_i1.png': r'''\[\mathrm{BPVHR}=-\frac{\mathrm{BPV}_p}{\mathrm{BPV}_F}=-\frac{\mathrm{BPV}_p}{\mathrm{BPV}_{\mathrm{CTD}}}\times\mathrm{CF}.\]''',
    'c4_p031_i1.png': r'''\begin{center}\small
\begin{tabular}{p{.18\linewidth}p{.32\linewidth}p{.32\linewidth}}
 & 预期利率上升 & 预期利率下降 \\\hline
利率互换合约 & 赚钱：收浮动、付固定；把久期改短 & 赚钱：收固定、付浮动；把久期改长 \\
债券期货合约 & 利率上升，债券价值下跌，国债期货合约报价下跌，做空；把久期改短，$D_T<D_P$，$HR<0$ & 利率下降，债券价值上升，国债期货合约报价上升，做多；把久期改长，$D_T>D_P$，$HR>0$ \\
\end{tabular}
\end{center}''',
    'c4_p033_i1.png': r'''\[\beta_T S=\beta_S S+N_f\beta_f F.\]''',
    'c4_p033_i2.png': r'''\[N_f=\frac{\beta_T-\beta_S}{\beta_f}\frac{S}{F}.\]''',
    'c4_p044_i1.png': r'''The value of a variance swap at time $t$ to the long position is
\[V_{\mathrm{long},t}=N_{\mathrm{variance}}\left[\frac{t}{T}\mathrm{RealizedVol}_{(0,t)}^2+\frac{T-t}{T}\mathrm{ImpliedVol}_{(t,T)}^2-\mathrm{strike}^2\right]\mathrm{PV}_t(T).\]
Here $\mathrm{RealizedVol}_{(0,t)}$ is realized volatility since initiation, $\mathrm{ImpliedVol}_{(t,T)}$ is implied volatility for the remaining life, and $\mathrm{PV}_t(T)$ is the present value at $t$ of one unit received at $T$.''',
    'c4_p045_i1.png': r'''\begin{align*}
R_{DC}&=(1+R_{FC})(1+R_{FX})-1\\
&=R_{FC}+R_{FX}+R_{FC}R_{FX}\approx R_{FC}+R_{FX}.
\end{align*}''',
    'c4_p045_i2.png': r'''\[R_{DC}=\sum_i w_iR_{DC,i}=\sum_iw_i\big[(1+R_{FC,i})(1+R_{FX,i})-1\big].\]''',
    'c4_p046_i1.png': r'''\[\sigma^2(R_{DC})\approx\sigma^2(R_{FC})+\sigma^2(R_{FX})+2\sigma(R_{FC})\sigma(R_{FX})\rho(R_{FC},R_{FX}).\]''',
    'c4_p046_i2.png': r'''\[\sigma(R_{DC})=\sigma(R_{FX})(1+R_{FC}).\]''',
    'c4_p058_i1.png': r'''\[\widehat\beta=\frac{\operatorname{Cov}(X,Y)}{\operatorname{Var}(X)}=\rho_{X,Y}\frac{\sigma_Y}{\sigma_X}.\]''',
    'c4_p059_i1.png': r'''\begin{align*}
R_{DC}&=\alpha+\beta R_{FX}+\varepsilon_t,\\
\text{hedge ratio}=\widehat\beta&=\rho(R_{DC},R_{FX})\frac{\sigma(R_{DC})}{\sigma(R_{FX})}.
\end{align*}''',
    'c4_p057_i1.png': r'''\begin{center}\small
\begin{tabular}{p{.32\linewidth}p{.26\linewidth}p{.26\linewidth}}
 & Buy / Invest & Sell / Borrow \\\hline
Implementing the carry trade & high-yield currency & low-yield currency \\
Trading the forward rate bias & forward discount currency & forward premium currency \\
\end{tabular}
\end{center}''',
}
