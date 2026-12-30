# Paired item contrasts in bits. Uses no participant reading times.
sc <- read.csv("results/sc_surprisal.csv")
a <- read.csv("data/StructuralCost_control.csv")
keys <- unique(a[a$wordID==a$root_i,c("sentID_in_dataset","root_i","setID","dep_length")])
v <- merge(keys,sc,by.x=c("sentID_in_dataset","root_i"),by.y=c("sentence","position"))
stopifnot(nrow(v)==90,all(table(v$setID,v$dep_length)==1))
byDist <- function(x) x[order(x$setID),grep("^surp_",names(x))]
diffs <- byDist(subset(v,dep_length==9))-byDist(subset(v,dep_length==0))
ci <- t(sapply(diffs,function(x) c(delta=mean(x),lo=t.test(x)$conf.int[1],hi=t.test(x)$conf.int[2])))
print(ci)
write.csv(ci,"results/paired.csv")
