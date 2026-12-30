# Refit the models of exercises 3 and 4 with the files of noise_compute.py.
# Run from the project root. All inputs and outputs are in results/.
setwd("results")
library(lme4)

gains <- function(d, key, new, set) {
  # d: regression table; key: its two columns that identify a word; new: one row per word, one column per lambda
  id <- function(a, b) paste(a, b)
  stopifnot(!anyDuplicated(new[,1:2]))
  m0 <- lmer(logRT ~ freq + length + freq_prev + length_prev + (1 | subject) + (1 | item), data = d, REML = FALSE,
             control = lmerControl(optimizer="bobyqa",optCtrl=list(rhoend=1e-8)), na.action=na.fail)
  stopifnot(is.null(m0@optinfo$conv$lme4$messages))
  current <- match(id(d[[key[1]]], d[[key[2]]]), id(new[[1]], new[[2]]))
  previous <- match(id(d[[key[1]]], d[[key[2]]] - 1), id(new[[1]], new[[2]]))
  stopifnot(!anyNA(current), !anyNA(previous))
  columns <- grep("^surp_lam", names(new), value = TRUE)
  gain <- sapply(columns, function(column) {
    d$surp <- as.numeric(scale(new[[column]][current]))
    d$surp_prev <- as.numeric(scale(new[[column]][previous]))
    m <- update(m0, . ~ . + surp + surp_prev, data = d)
    stopifnot(is.null(m@optinfo$conv$lme4$messages),nobs(m)==nrow(d),nobs(m0)==nrow(d))
    as.numeric(logLik(m) - logLik(m0)) / nobs(m0)
  })
  data.frame(set = set, model = sub("surp_", "", columns), dloglik = gain)
}

ns <- read.csv("ns_verbs.csv")
sc <- read.csv("sc_verbs.csv")
ns_runs <- read.csv("ns_runs.csv")
sc_runs <- read.csv("sc_runs.csv")
drop_run <- function(d) d[, names(d) != "run"]

out <- gains(sc, c("sentence", "position"), read.csv("sc_exact.csv"), "sc exact")
for (r in unique(sc_runs$run))
  out <- rbind(out, gains(sc, c("sentence", "position"), drop_run(sc_runs[sc_runs$run == r, ]), paste("sc run", r)))
for (r in unique(ns_runs$run))
  out <- rbind(out, gains(ns, c("story", "zone"), drop_run(ns_runs[ns_runs$run == r, ]), paste("ns run", r)))
pooled <- aggregate(cbind(surp_lam1, surp_lam2, surp_lam4, surp_lam8) ~ zone + story, ns_runs, mean)
out <- rbind(out, gains(ns, c("story", "zone"), pooled[, c("story", "zone", paste0("surp_lam", c(1, 2, 4, 8)))], "ns pooled S=200"))
out <- rbind(out, gains(ns, c("story", "zone"), read.csv("ns_last20.csv"), "ns last 20 words"))
wide <- read.csv("ns_window200.csv")
short <- read.csv("ns_window20_paired.csv")
stopifnot(nrow(short)==1848,nrow(wide)==1848,identical(short[1:2],wide[1:2]))
out <- rbind(out, gains(ns,c("story","zone"),wide,"ns window 200"),
                  gains(ns,c("story","zone"),short,"ns window 20 paired"))
write.csv(out, "noise_loglik.csv", row.names = FALSE)

# Check the archived 200-word scores with other item definitions and story exclusions.
# The intact full and last-20 scores are kept separate from the finite predictions.
intact <- read.csv("ns_last20.csv")
stories <- lapply(1:10,function(i) read.csv(sprintf("ns/story%d.csv",i))[,c("story","zone","surp_full")])
full <- do.call(rbind,stories)
names(full)[3] <- "surp_lamFull"
ext <- merge(wide,full,by=c("story","zone"))
stopifnot(nrow(ext)==nrow(wide))
keys <- c("story","zone")
by_group <- function(d,label){
  rbind(gains(d,keys,ext,paste(label,"wide")),
        gains(d,keys,merge(short,intact,by=keys),paste(label,"paired")),
        gains(d,keys,pooled[,c(keys,paste0("surp_lam",c(1,2,4,8)))],paste(label,"pooled")))
}
groups <- rbind(by_group(ns,"form"),
                by_group(transform(ns,item=interaction(story,zone,drop=TRUE)),"position"),
                by_group(transform(ns,item=story),"story"))
omitted <- lapply(1:10,function(i) gains(ns[ns$story!=i,],keys,ext,paste("omit",i)))
write.csv(rbind(groups,do.call(rbind,omitted)),"window_checks.csv",row.names=FALSE)

# Exercise 4(d): differences between two conditions, with standard errors, without and with lossy surprisal
sc$condition <- relevel(factor(gsub("[^A-Za-z0-9]", "", sc$condition)), ref = "Baseline")  # "2SRC" for 2xSRC
m_cond <- lmer(logRT ~ freq + length + freq_prev + length_prev + condition + (1 | subject) + (1 | item), data = sc, REML = FALSE)
m_cond_lam <- update(m_cond, . ~ . + surp_lam8 + surp_lam8_prev)
difference <- function(m, a, b) {
  a <- paste0("condition", a); b <- paste0("condition", b); v <- as.matrix(vcov(m))
  c(estimate = unname(fixef(m)[a] - fixef(m)[b]), se = sqrt(v[a, a] + v[b, b] - 2 * v[a, b]))
}
for (pair in list(c("ORC", "PP"), c("SRC", "PP"), c("2SRC", "SRC"), c("2ORC", "ORC"), c("PP9", "PP0")))
  cat(pair[1], "-", pair[2], ": without", round(difference(m_cond, pair[1], pair[2]), 4),
      " with", round(difference(m_cond_lam, pair[1], pair[2]), 4), "\n")

# sensitivity.R checks the primary grid. The item checks above use supplemental draws.
summary <- out[grepl(" run ",out$set),]
wins <- do.call(rbind,lapply(split(summary,summary$set),function(x) x[which.max(x$dloglik),]))
print(table(substr(wins$set,1,2),wins$model))
