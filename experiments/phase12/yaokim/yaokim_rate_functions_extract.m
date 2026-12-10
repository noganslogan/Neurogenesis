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