# Run from the repository root after exercises 1 and 2. Uses the same scores throughout.
suppressPackageStartupMessages(library(lme4))
ns <- read.csv("results/ns_verbs.csv")
sc <- read.csv("results/sc_verbs.csv")
analyse <- function(d, label) {
  cat(label, nrow(d), "\n")
  m <- lmer(logRT ~ freq + length + freq_prev + length_prev +
            (1 | subject) + (1 | item), d, REML=FALSE, na.action=na.fail)
  dist <- update(m, . ~ . + distance)
  predictors <- c("lam1","lam2","lam4","lam8","full")
  gain <- sapply(predictors, function(k) {
    var <- paste0("surp_", k)
    fit <- update(m, as.formula(paste(". ~ . +", var, "+", paste0(var, "_prev"))))
    stopifnot(nobs(fit)==nrow(d))
    if (isSingular(fit)) warning("Singular fit in ",label," ",k)
    as.numeric(logLik(fit)-logLik(m)) * 1000/nrow(d)
  })
  result <- data.frame(analysis=label, n=nrow(d), items=length(unique(d$item)),
                beta=unname(fixef(dist)["distance"]), p=anova(m,dist)[2,"Pr(>Chisq)"],
                t(gain), best_lossy=names(which.max(gain[1:4])), best_all=names(which.max(gain)))
  print(result)
  result
}
# All 450 sentence-specific sets of predictors can be recovered from the main table.
# Changing the population changes scaling, but affine rescaling leaves ML fits unchanged.
read_sc <- function(split) {
  a <- read.csv(paste0("data/StructuralCost_",split,".csv"))
  ok <- a$reactionTime >= 100 & a$reactionTime <= 3000
  a$sentence_ok <- as.logical(ave(as.integer(ok),interaction(a$participantID,a$sentID_in_dataset,drop=TRUE),FUN=min))
  a <- a[ok & a$wordID==a$root_i,]
  data.frame(subject=a$participantID, sentence=a$sentID_in_dataset, logRT=log(a$reactionTime),
             accurate=a$accuracy >= .70, sentence_ok=a$sentence_ok)
}
all_sc <- rbind(read_sc("critical"),read_sc("control"))
keys <- sc[!duplicated(sc$sentence),setdiff(names(sc),c("subject","logRT"))]
stopifnot(nrow(keys)==450)
trials <- merge(all_sc,keys,by="sentence")
stopifnot(nrow(trials)==42517, sum(trials$accurate)==nrow(sc))
out <- rbind(analyse(ns,"NS_form"),
             analyse(transform(ns,item=interaction(story,zone,drop=TRUE)),"NS_position"),
             analyse(transform(ns,item=story),"NS_story"),
             analyse(sc,"SC_456_verb"),
             analyse(subset(trials,accurate & sentence_ok),"SC_456_sentence"),
             analyse(trials,"SC_475_verb"),
             analyse(subset(trials,sentence_ok),"SC_475_sentence"),
             analyse(subset(sc,item!="exp2_21"),"SC_no_control21"),
             analyse(subset(sc,item!="exp1_60"),"SC_no_critical60"))
write.csv(out,"results/sensitivity.csv",row.names=FALSE)
