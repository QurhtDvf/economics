"""Annual transition of children, working-age and elderly cohorts."""
def project_groups(children,working_age,elderly,years=10,births=.67,net_migration=.30,
                   child_mortality=.0005,working_mortality=.002,elderly_mortality=.045):
    if min(children,working_age,elderly)<0 or years<1: raise ValueError("Invalid population inputs")
    out=[]
    c,w,e=map(float,(children,working_age,elderly))
    for year in range(1,years+1):
        c_to_w=c/15.; w_to_e=w/50.
        c=c*(1-child_mortality)-c_to_w+births+net_migration*.10
        w=w*(1-working_mortality)-w_to_e+c_to_w+net_migration*.75
        e=e*(1-elderly_mortality)+w_to_e+net_migration*.15
        out.append({"year_ahead":year,"children":c,"working_age":w,"elderly":e,"total":c+w+e})
    return out
