1;
%% Phase 1.2 driver (Neurogenesis project). Rate functions below the marker are Yao & Kim's,
%% unmodified (BSD-3, see LICENSE_YaoKim_BSD3.txt). msc_s reproduces their msc from
%% Methods4.3/reducedDA_autoreceptors.m with sdat exposed as an argument (frac = 1, th = mao = 1).
function dy = msc_s(t, y, sdat, auto_on)
  sc = 1; k3 = 10; k4 = 400; th = 1; mao = 1;
  ld = y(1); cda = y(2); vda = y(3); eda = y(4);
  dy = zeros(4,1);
  dy(1) = th*VTH(cda,eda,auto_on,sc) - VAADC(ld,sc);
  dy(2) = VAADC(ld,sc) - VMAT(cda,vda,sc) + sdat*VDAT(eda,sc) - k3.*cda.*sc;
  dy(3) = VMAT(cda,vda,sc) - fire(t).*vda.*sc;
  dy(4) = fire(t).*vda.*sc - sdat*VDAT(eda,sc) - mao*VCATAB(eda,sc) - k4.*eda.*sc;
end

%% ---- Yao & Kim rate functions (unmodified extract) ----
% Subfunctions

function a = VAADC(b,sc)
k1  = 130; 
V =   10000.*sc;  
a = V.*b./(k1 + b);
end

function a = VCATAB(b,sc)
k1 = 3;
k2 = 30;
a = (k2.*b./(k1 + b)).*sc;
end

function a = VDAT(b,sc)
k = (1).*.2; 
a = 8000.*(b./(k + b)).*sc;
end

function a = VMAT(b,c,sc)
k = 3;
V = 7082;  
a = ((V.*b./(k + b))-(40).*c).*sc;
end

function a = VTH(d,e,auto_on,sc)
k1 = 160;
k11 = 110;
ktyr = 46;
kbh4 = 60;
vmax = 125;
b=126;
c=319;
if auto_on
    auto = ((4.5)./(8.*(e/0.002024).^4 + 1) + 0.5);
else
    auto = 1;
end
a = ((0.56)./(1 + b./k1)).*auto.*(vmax.*b.*c)./(b.*c + ktyr.*c + ktyr.*kbh4.*(1 + d./k11)).*sc;
end

function f=fire(t)
f = 1.0;
end
%% ---- run ----

opts = odeset('RelTol',1e-8,'AbsTol',1e-12);
fopts = optimset('TolFun',1e-14,'TolX',1e-14,'MaxIter',2000);
for auto_on = [1 0]
  for sdat = [1.5 1 0.5 0]
    Y0 = [0.356; 2.65; 81.03; 0.0020];
    [T,Y] = ode23s(@(t,y) msc_s(t,y,sdat,auto_on), [0 5000], Y0, opts);
    y = Y(end,:)';
    [y, fval, info] = fsolve(@(z) msc_s(0,z,sdat,auto_on), y, fopts);
    printf('RESULT auto=%d sdat=%.2f ld=%.15g cda=%.15g vda=%.15g eda=%.15g maxres=%.3g info=%d\n', auto_on, sdat, y(1), y(2), y(3), y(4), max(abs(fval)), info);
  end
end
