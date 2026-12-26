"""Instrument warning transitions using separate activation and clear thresholds."""

class Warning:
    def __init__(self,on,off):
        self.on,self.off,self.active=on,off,False
    def update(self,value):
        before=self.active
        if self.active and value<=self.off: self.active=False
        elif not self.active and value>=self.on: self.active=True
        return self.active!=before

def analyze(data):
    guards={"temperature":Warning(105,95),"rpm":Warning(4000,3500)}
    transitions=[]
    for index,sample in enumerate(data["samples"]):
        values={"temperature":sample["temp"],"rpm":sample["rpm"]}
        for name,guard in guards.items():
            if guard.update(values[name]):
                transitions.append({"sample":index,"signal":name,"active":guard.active})
    return {"transitions":transitions,"active_warnings":sorted(name for name,g in guards.items() if g.active),
            "max_speed":max((x["speed"] for x in data["samples"]),default=0)}
