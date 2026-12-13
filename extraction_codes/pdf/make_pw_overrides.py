import json
from pathlib import Path
mapping={
'pw_p095_i1.png':r'\[\begin{aligned}\mathrm{EffDur}&=\frac{PV_{-}-PV_{+}}{2(\Delta\mathrm{Curve})PV_0},\\\mathrm{EffCon}&=\frac{PV_{-}+PV_{+}-2PV_0}{(\Delta\mathrm{Curve})^2PV_0}.\end{aligned}\]',
'pw_p097_i3.png':r'\[\mathrm{KeyRateDur}_k=-\frac{1}{PV}\frac{\Delta PV}{\Delta r_k},\qquad r_k\text{ is the }k\text{th key rate}.\]',
'pw_p097_i4.png':r'\[\sum_{k=1}^{n}\mathrm{KeyRateDur}_k=\mathrm{EffDur}.\]',
'pw_p099_i3.png':r'\[\begin{aligned}R_{DC}&=(1+R_{FC})(1+R_{FX})-1 &&\text{(single asset)},\\R_{DC}&=\sum_i\omega_i(1+R_{FC,i})(1+R_{FX,i})-1 &&\text{(portfolio)}.\end{aligned}\]',
'pw_p100_i1.png':r'\[F_{T,DC/FC}=S_{0,DC/FC}\frac{(1+r_{DC})^{T}}{(1+r_{FC})^{T}}.\]',
'pw_p101_i1.png':r'\[E(S_{T,DC/FC})=S_{0,DC/FC}\frac{(1+r_{DC})^{T}}{(1+r_{FC})^{T}}.\]',
'pw_p114_i2.png':r'\[PV=\frac{(\mathrm{MRR}+\mathrm{QM})FV/m}{\left(1+\frac{\mathrm{MRR}+\mathrm{DM}}{m}\right)^1}+\frac{(\mathrm{MRR}+\mathrm{QM})FV/m}{\left(1+\frac{\mathrm{MRR}+\mathrm{DM}}{m}\right)^2}+\cdots+\frac{(\mathrm{MRR}+\mathrm{QM})FV/m+FV}{\left(1+\frac{\mathrm{MRR}+\mathrm{DM}}{m}\right)^N}.\]',
'pw_p115_i2.png':r'\[PV=\frac{(\mathrm{MRR}+\mathrm{QM})FV/m}{\left(1+\frac{\mathrm{MRR}+\mathrm{Z\!\!\!-DM}}{m}\right)^1}+\frac{(z_2+\mathrm{QM})FV/m}{\left(1+\frac{z_2+\mathrm{Z\!\!\!-DM}}{m}\right)^2}+\cdots+\frac{(z_N+\mathrm{QM})FV/m+FV}{\left(1+\frac{z_N+\mathrm{Z\!\!\!-DM}}{m}\right)^N}.\]',
'pw_p118_i2.png':r'\[\mathrm{EffSpreadDur}=\frac{PV_{-}-PV_{+}}{2(\Delta\mathrm{Spread})PV_0}.\]',
'pw_p119_i1.png':r'\[\begin{aligned}\mathrm{EffRateDur}_{FRN}&=\frac{PV_{-}-PV_{+}}{2(\Delta\mathrm{MRR})PV_0},\\\mathrm{EffSpreadDur}_{FRN}&=\frac{PV_{-}-PV_{+}}{2(\Delta\mathrm{DM})PV_0}.\end{aligned}\]',
'pw_p119_i2.png':r'\[\text{Expected excess spread for the period}\approx\mathrm{Spread}_0t-\mathrm{EffSpreadDur}\,\Delta\mathrm{Spread}_{\text{period}}-\mathrm{POD}\times\mathrm{LGD}\times t.\]',
'pw_p125_i1.png':r'\[\text{Expected excess return}\approx\mathrm{Spread}\times t-\mathrm{EffSpreadDur}\times\Delta\mathrm{Spread}-\mathrm{POD}\times\mathrm{LGD}\times t.\]',
'pw_p130_i2.png':r'\[\text{CDS price}\approx\text{Notional}\left[1+(\text{Fixed coupon}-\text{CDS spread})\mathrm{EffSpreadDur}_{CDS}\right].\]',
'pw_p131_i2.png':r'\[\begin{aligned}\%\Delta\mathrm{Price}^{\text{CDS spread}}&\approx-\Delta\mathrm{CDSSpread}\times\mathrm{EffSpreadDur}_{CDS},\\\Delta\mathrm{Price}^{\text{CDS spread}}&\approx\mathrm{NP}\left(-\Delta\mathrm{CDSSpread}\times\mathrm{EffSpreadDur}_{CDS}\right).\end{aligned}\]'
}
out=Path(__file__).resolve().parent / 'ocr_data' / 'pw_formula_overrides.json';out.write_text(json.dumps(mapping,ensure_ascii=False,indent=2)+'\n')
print(out,len(mapping))
