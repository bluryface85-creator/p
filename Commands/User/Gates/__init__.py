from . import sh, msh, st, mst, pp1, mpp1, rz, mrz

def register(client):
    sh.register(client)
    msh.register(client)
    st.register(client)
    mst.register(client)
    pp1.register(client)
    mpp1.register(client)
    rz.register(client)
    mrz.register(client)
