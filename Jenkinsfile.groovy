@Library('Cumulus@1.3-stable') _

// Bouwt de publicatie (MkDocs Material) en zet ze op de branch gh-pages van milieuinfo/codelijst-csor-ontology,
// zodat GitHub Pages ze toont op https://milieuinfo.github.io/codelijst-csor-ontology/.
// Naar het model van milieuinfo/inspectie. De pagina's worden bij de build uit csor.ttl gegenereerd
// (hook scripts/mkdocs_ontologie.py); dit project heeft geen Maven-build.

pipeline {

  agent {
    kubernetes {
      inheritFrom 'jenkins-jenkins-agent'
      yaml podBuilder.from([maven.podSpec(25, 'ubuntu'), dind.podSpec()])
    }
  }

  options {
    disableConcurrentBuilds()
  }

  environment {
    GH_PAGES_BRANCH = 'gh-pages'
    GITHUB_REPO     = 'milieuinfo/codelijst-csor-ontology'
  }

  stages {

    stage('CI') {
      when {
        expression { git.notSkipCi() }
      }

      stages {

        stage('Docs (MkDocs)') {
          steps {
            container('maven') {
              // De pod heeft geen route naar de publieke PyPI: pip gaat via de PyPI-remote van
              // Artifactory met de alleen-lezen-credentials van de maven-container. Python draait in
              // een apart image via de dind-daemon.
              sh '''
                set -e
                ROOT="$(pwd)"

                PYPI_REPO="pypi"
                for repo in pypi pypi-virtual pypi-local; do
                  if curl -s --netrc -o /dev/null -w "%{http_code}" --max-time 20 \
                      "https://repo.omgeving.vlaanderen.be/artifactory/api/pypi/$repo/simple/mkdocs/" \
                      | grep -q "200"; then
                    PYPI_REPO="$repo"
                    break
                  fi
                done
                echo "Using Artifactory PyPI repository: $PYPI_REPO"

                # De credentials gaan in een bestand, niet op de opdrachtregel: zo komen ze nooit in de log.
                PIP_CONF="$ROOT/.pip-artifactory.conf"
                trap 'rm -f "$PIP_CONF"' EXIT
                printf '[global]\nindex-url = https://%s:%s@repo.omgeving.vlaanderen.be/artifactory/api/pypi/%s/simple\n' \
                    "$bamboo_artifactory_ro_user" "$bamboo_artifactory_ro_password" "$PYPI_REPO" > "$PIP_CONF"

                docker run --rm \
                    -v "$ROOT":/workspace \
                    -w /workspace \
                    -v "$PIP_CONF":/tmp/pip.conf:ro \
                    -e PIP_CONFIG_FILE=/tmp/pip.conf \
                    -e PIP_TRUSTED_HOST=repo.omgeving.vlaanderen.be \
                    -e PIP_DISABLE_PIP_VERSION_CHECK=1 \
                    -e PIP_ROOT_USER_ACTION=ignore \
                    acd-docker.repository.milieuinfo.be/library/python:3.12-alpine \
                    sh -c 'pip install --quiet -r requirements-docs.txt && mkdocs build --strict'

                touch site/.nojekyll
              '''
            }
          }
          post {
            always {
              archiveArtifacts artifacts: 'site/**', allowEmptyArchive: true, fingerprint: true
            }
          }
        }

        stage('Deploy docs to GitHub Pages') {
          when {
            branch 'main'
          }
          steps {
            container('jnlp') {
              script {
                git.withGitAuth {
                  sh '''
                    set -e
                    REPO_URL=$(git config --get remote.origin.url)
                    rm -rf .gh-pages-deploy
                    git clone --depth 1 --branch "$GH_PAGES_BRANCH" "$REPO_URL" .gh-pages-deploy \
                        || git clone --depth 1 "$REPO_URL" .gh-pages-deploy

                    cd .gh-pages-deploy
                    git checkout -B "$GH_PAGES_BRANCH"
                    # Enkel de bestanden op het hoogste niveau verwijderen, nooit .git zelf.
                    find . -mindepth 1 -maxdepth 1 ! -name '.git' -exec rm -rf {} +
                    cp -R ../site/. .

                    git config user.email "$GIT_USER_EMAIL"
                    git config user.name "$GIT_USER_NAME"
                    git add -A
                    if ! git diff --cached --quiet; then
                      git commit -m "docs: deploy from ${BUILD_TAG}"
                      git push origin "$GH_PAGES_BRANCH"
                    else
                      echo "No changes to deploy"
                    fi
                  '''
                }
              }
            }
          }
        }
      }
    }
  }
}
