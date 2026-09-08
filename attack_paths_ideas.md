## Azure Artifacts Feeds

>There's seems to be a feature to allow external version of a package from public registry and is disabled by default but could be enabled with the right permission, it says that  we must be a `Feed Owner`


+ By having permission to trigger a package to be cached from an upstream source, you might be able to force an older version of a package that might have know vulnerabilities

+ User/Groups with collaborator or higher privileges can install packages from upstream sources (from org and other org from same entra, i think), which could led to a backdoor being installed in packages that will run on devices

> rename the local source and yours upstream source in order to force the developper to fetch from your custom upstream source since the version will be only available on the feed

+ If you have permission you can even add your feed as an upstream sources for another feed in the same org or even from a different org and you can also move them up so it will be fetch first.

> Example : colorama v1 on dev machine i published a universal package called colorama v2, it could overrite the one on the dev machine when the developper runs an `az artifacts universal download`. It might require some additionnal social engineering with it, it will al


+ we can publish an artifact to azure devops with : 

```pwsh
az artifacts universal publish \
  --organization "https://dev.azure.com/adohound-rd" \
  --project "Test Project 2" \
  --scope project \
  --feed "test-feed-project2-1" \
  --name "adoooo" \
  --version "1.0.0" \
  --description "My package description" \
  --path "/home/berg/Documents/Tools/adohound-latest/.cargo"
```

+ so this adds another attack path where we publish our own package that would get executed on a machine


### Migrate Azure Repos to GitHub

+ Might have an hybrid edge where we could steal the Github PAT has it is necessary to configure it in order to perform the migration