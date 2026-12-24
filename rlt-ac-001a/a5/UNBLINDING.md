# Unblinding

Opened after the verdicts were frozen in commit `6f7e0361a2ea453f69090d384421c528b5da3182`. Challenge and commitment: `bfeec9d5489de44cfa7a0199727f8915b38289ae`.

`unblinded/sealed/` holds the key, salt, corpus generator and oracles. The same content was published encrypted at the freeze as `custody.tar.enc`:

```sh
openssl enc -d -aes-256-cbc -pbkdf2 -iter 600000 -in custody.tar.enc -pass pass:ddfab13526ff77aab5b90b6731544264c8ee893aab1db94b | tar -t
```

`tools/score.py` checks both commitments and the frozen verdicts before it scores.
