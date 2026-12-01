# Chapter 08: Cloud, Containers and DevOps

> **In one minute:** An FDE ships into *the customer's* infrastructure, under their network rules, security policies and change processes. That's very different from deploying to your own cloud account. This chapter gives you the deployment skills the field demands: choosing a deployment model (SaaS, single-tenant, customer cloud, on-prem, air-gapped), the Linux and Git habits that keep you effective on someone else's machines, building small, non-root container images, choosing between managed container platforms and Kubernetes, the networking that causes most deployment failures (private endpoints, private DNS, egress, corporate proxies), keeping model traffic within a required geography, infrastructure as code, CI/CD without long-lived secrets, and environment design. The Dockerfile and Terraform shown here were built and validated in this session.

**You will be able to:**
- Choose a deployment model for an AI system and explain its consequences for data, updates and support.
- Build a multi-stage, non-root container image, and explain each hardening choice.
- Design private networking for an AI service, including the private DNS step most teams get wrong.
- Choose a model deployment type that meets a data-residency requirement, by reading the provider's own terms.
- Set up infrastructure as code and CI/CD that deploys without storing cloud secrets in the pipeline.

**Key terms:**
- **Deployment model:** where the system runs and who operates it: vendor SaaS, single-tenant, the customer's cloud account, on-prem, air-gapped.
- **Container image:** a packaged, immutable filesystem plus metadata that runs the same way anywhere a container runtime exists.
- **Multi-stage build:** a Dockerfile with separate build and runtime stages, so build tools don't ship in the final image.
- **VNet / VPC:** a private, isolated network inside a cloud provider (Azure: Virtual Network; AWS/GCP: Virtual Private Cloud).
- **Private endpoint / PrivateLink:** a private IP address in your network that connects to a cloud service without crossing the public internet.
- **Private DNS zone:** DNS records, visible only inside your network, that make a service's normal hostname resolve to its private IP.
- **Egress:** outbound traffic from your network. Controlling egress decides what your system can reach.
- **Infrastructure as code (IaC):** declaring infrastructure in versioned files that a tool turns into real resources.
- **OIDC federation (workload identity):** a CI job proving its identity to a cloud provider with a short-lived token, instead of a stored secret.
- **Managed identity:** a cloud-managed identity for a workload, so the service authenticates to other services without any key.

## Mind map

```mermaid
mindmap
  root((Cloud and DevOps for FDEs))
    Deployment models
      Vendor SaaS
      Single-tenant
      Customer cloud
      On-prem
      Air-gapped
    Field basics
      Linux and shell
      Git in customer repos
    Containers
      Multi-stage
      Non-root
      Pinned base images
      Scanning
    Running them
      Managed container platforms
      Kubernetes
      Probes
    Networking
      VNet and subnets
      Private endpoints
      Private DNS
      Egress and proxies
      TLS inspection
    Model hosting
      Deployment types
      Data residency
      Provider data terms
    IaC
      Terraform or OpenTofu
      State and locking
      Plan as change control
    CI CD
      OIDC no stored secrets
      Promote one artifact
      Approvals
    Secrets
      Key vaults
      Managed identity
    Environments
      Dev stage prod
      Masked data in non-prod
```

## Why this matters for an FDE

In demos, AI runs in your company's cloud with public endpoints and broad permissions. In regulated enterprises it almost never does. The usual requirements look like this:

- **"Data must stay in India."** Not just storage: model inference too.
- **"No public endpoints."** Every service is reachable only from inside the customer's network.
- **"You deploy through our pipeline, with our approvals, in our change window."**
- **"No long-lived keys."** Identities are managed by the customer's identity platform.
- **"Your container must pass our image scan."**

Each is reasonable, and each can stall a pilot for weeks if you discover it late. Deployment work is where Chapter 02's "late veto" anti-pattern most often strikes. The FDE who arrives with a deployment design that already meets these requirements turns the security review (Chapter 30) from a gate into a formality.

> **Common misconception:** "Infrastructure is the customer's IT team's job." → In most engagements, IT gives you a subscription, a network and a set of rules. Making your system work *within* those rules is your job, and so is explaining it clearly enough that IT can approve and operate it.

## 1. Deployment models: where does it run?

**Core idea:** the deployment model decides who controls the data, who operates the system, how updates happen and which models you can use, so settle it early.

| Model | What it means | Data control | Updates | Model access | Typical when |
|---|---|---|---|---|---|
| **Vendor SaaS (multi-tenant)** | Runs in your company's cloud, shared across customers | Vendor-held, under contract | Continuous, by the vendor | Anything the vendor offers | Low-sensitivity data; fast start |
| **Single-tenant / dedicated** | A separate instance per customer, in the vendor's cloud | Vendor-held, isolated | Vendor-managed, scheduled | Anything the vendor offers | Mid-sensitivity data; isolation required |
| **Customer cloud (VPC / "bring your own cloud")** | Runs in the customer's cloud account; often operated by the vendor | Customer-held | Coordinated releases | Models available in the customer's cloud and region | Regulated industries, as at Sahyadri |
| **On-prem** | Customer data centre | Customer-held | Customer change process | Self-hosted models only (Chapter 20), or API calls if egress is allowed | Legacy-heavy or sovereignty-driven customers |
| **Air-gapped** | No internet connectivity at all | Customer-held | Physical or offline transfer of artefacts | Self-hosted models only | Defence, some government, critical infrastructure |

Two consequences are easy to miss:
1. **The model menu shrinks as control grows.** In a customer cloud you can use only the models that provider offers *in that region*. On-prem and air-gapped deployments need self-hosted models and GPUs. This feeds directly into model selection (Chapter 12).
2. **Operations change hands.** Air-gapped deployments mean every update is a project: dependencies, images and models must be packaged and transferred. Plan for that from the first day, not at the end.

**So what.** Ask "where will this run, and who will operate it?" in the first technical meeting, and write the answer into the scope document (Chapter 39).

## 2. Field basics: Linux, shell and Git on someone else's machines

**Core idea:** you'll often debug through a jump host, a virtual desktop or a locked-down laptop, so the basic tools need to be second nature.

**The diagnostic toolkit to know cold:**

| Question | Tools |
|---|---|
| Is the service running? What's it saying? | `ps`, `systemctl status`, `journalctl`, `docker ps`, `docker logs`, `kubectl get pods`, `kubectl logs` |
| Can I reach it? | `curl -v`, `nc -vz host port` |
| What does this name resolve to? | `dig`, `nslookup` (the first check for private endpoints, §6) |
| Is TLS working? Who issued this certificate? | `openssl s_client -connect host:443 -showcerts` (essential behind TLS-inspecting proxies) |
| Is the disk full? Out of memory? | `df -h`, `du -sh`, `free -m`, `top` |
| What environment am I in? | `env` (careful: it prints secrets), `whoami`, `hostname`, `cat /etc/os-release` |

**Git in customer repositories:**
- Follow *their* branching model and review rules. Protected main branches and mandatory reviews are normal.
- Small, reviewable pull requests with clear descriptions. The customer's engineers are your reviewers, and their trust grows with each clean PR.
- Never commit secrets, data samples or notebooks with outputs containing customer data. Add secret scanning to pre-commit hooks (Chapter 05).
- Know where the code legally belongs. IP ownership of code written in the customer's repository is a contract question (Chapter 39). Never copy it to personal or public repositories.

## 3. Containers: small, non-root, reproducible

**Core idea:** package each service as a container image that is small, runs without root privileges, and is built reproducibly from pinned inputs.

**Intuition.** A container is a sealed lunchbox. The kitchen (the build) can be messy, but only the meal goes in the box, and anyone can eat it anywhere without your kitchen.

**Precision.** Docker's own best-practice guide recommends:
- **Multi-stage builds**, which "let you reduce the size of your final image, by creating a cleaner separation between the building of your image and the final output."
- **A non-root user:** "If a service can run without privileges, use `USER` to change to a non-root user."
- **`.dockerignore`**, to keep files that aren't needed (and secrets, such as `.env`) out of the build context.
- **Pinning base images**, because "image tags are mutable, meaning a publisher can update a tag to point to a new image." For full supply-chain integrity, pin to a specific digest ([Docker docs](https://docs.docker.com/build/building/best-practices/)).

The Dockerfile we built for Chapter 06's API:

```dockerfile
# ---- build stage: install dependencies into a virtualenv ----
FROM python:3.14-slim AS build
WORKDIR /opt
RUN python -m venv /opt/venv
COPY requirements.txt .
RUN /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

# ---- runtime stage: only the venv and the app, running as non-root ----
FROM python:3.14-slim
RUN useradd --create-home --uid 10001 appuser
COPY --from=build /opt/venv /opt/venv
WORKDIR /app
COPY app/ ./app/
USER appuser
ENV PATH="/opt/venv/bin:$PATH" PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**What we measured (Docker 29.9.3):** the image built successfully at **247 MB**. Inside the container, `whoami` returned **`appuser`**. A streaming request to the running container returned `200` with `content-type: text/event-stream`. The response also carried `x-accel-buffering: no`, a header that tells nginx-style proxies not to buffer the stream, which helps with Chapter 06's proxy-buffering problem.

**Further hardening a security team will ask about:**
- **Pin by digest** in production (`python:3.14-slim@sha256:…`), and update deliberately.
- **Scan images** for known vulnerabilities in CI, using the customer's scanner (many enterprises mandate one).
- **Use a read-only root filesystem** where possible; write only to mounted volumes.
- **Never bake secrets or model API keys into images.** Inject them at runtime (§10).
- **Push to the customer's private registry** in their tenant, not a public one.
- **Large ML images** (PyTorch, CUDA) can be many gigabytes. Separate model weights from code images where possible (Chapter 20), and expect slow pulls in restricted networks.

**So what.** Hand the customer's security team your Dockerfile with one sentence of rationale per line. A clear Dockerfile with nothing to hide shortens container approval reviews considerably.

## 4. Running containers: managed platforms or Kubernetes?

**Core idea:** use the simplest platform the customer already supports. Kubernetes is powerful, but it's a whole platform to operate.

| Option | Examples (as of Nov 2026) | Pick when | Watch out for |
|---|---|---|---|
| **Managed container platform** | Azure Container Apps, Azure App Service, AWS ECS/Fargate, App Runner, Google Cloud Run | Most pilot and production AI services; small teams | Platform limits (request timeouts, GPU availability, networking options) |
| **Managed Kubernetes** | AKS, EKS, GKE | The customer already runs Kubernetes with a platform team; complex multi-service systems; GPU node pools | Operational complexity; you need the customer's platform team on board |
| **VMs** | Plain virtual machines with systemd or Docker | On-prem or very constrained environments; quick, isolated workloads | Manual patching, scaling and recovery |

If you do deploy to Kubernetes (latest release 1.37.2 as of Oct 2026, per [kubernetes.io](https://kubernetes.io/releases/)), configure health probes correctly. Kubernetes uses three ([Kubernetes docs](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/); wording from a summary of the page ⚠ Verify):
- **Startup probes** check whether the application has started. They protect slow-starting containers, such as services loading models.
- **Liveness probes** decide when to restart a container.
- **Readiness probes** decide when a container is ready to accept traffic.

**The AI-specific probe mistake:** don't make the *liveness* probe call the LLM provider. If the provider has an outage, every pod fails liveness and gets restarted in a loop, turning a dependency outage into a self-inflicted one. Liveness checks "is *this process* healthy?" Readiness can check critical dependencies; and the provider's health belongs in monitoring and fallbacks (Chapter 32).

**So what.** Before choosing, ask the customer's platform team "what do you already run and support?" A slightly less elegant platform they operate confidently beats a better one they have to learn during your pilot.

## 5. Networking: where most deployments actually fail

**Core idea:** in enterprise clouds, most "it doesn't work" problems are networking problems: a missing private DNS record, blocked egress, or a proxy that intercepts TLS.

**Intuition.** Think of a gated housing society. Each building (service) has an internal address. The gate (firewall) decides who goes in and out. The society directory (private DNS) tells residents where each building is. If the directory still lists a building's *public* address, residents walk out of the gate and get stopped, even though the building is right next door.

```mermaid
flowchart LR
  subgraph Customer["Customer Azure tenant - South India"]
    subgraph VNet["VNet 10.20.0.0/16"]
      APP["AI service<br/>container platform"]
      PE1["Private endpoint<br/>model service"]
      PE2["Private endpoint<br/>Key Vault"]
      PE3["Private endpoint<br/>Storage and search"]
      DNS["Private DNS zones<br/>privatelink.*"]
    end
    FW["Egress firewall<br/>allow-list only"]
  end
  OP["On-prem claims DB<br/>via VPN or ExpressRoute"]
  USERS["Staff in Teams<br/>and the claims portal"]
  APP --> PE1 & PE2 & PE3
  APP -. "name lookups" .-> DNS
  APP --> FW
  APP <--> OP
  USERS --> APP
  FW -. "blocked by default" .-> NET(("Internet"))
```

**Precision.**
- **Private endpoints.** Microsoft defines a private endpoint as "a network interface that uses a private IP address from your virtual network," connecting "privately and securely to a service that's powered by Azure Private Link" ([Microsoft Learn](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-overview)). AWS offers the equivalent for Bedrock through PrivateLink, letting you "access Amazon Bedrock as if it were in your VPC, without the use of an internet gateway, NAT device, VPN connection, or Direct Connect connection" ([AWS docs](https://docs.aws.amazon.com/bedrock/latest/userguide/vpc-interface-endpoints.html)). Google Cloud uses VPC Service Controls to build perimeters around services such as Vertex AI ([Google Cloud docs](https://cloud.google.com/vertex-ai/docs/general/vpc-service-controls) ⚠ unverified link: not read this session).
- **Private DNS: the step teams miss.** A private endpoint gives the service a private IP, but your code still calls the service's *normal hostname*. Unless a private DNS zone (linked to your VNet) maps that hostname to the private IP, the name resolves to the public address, and the call fails because public access is disabled. **First check whenever a private service is "unreachable": run `nslookup <service-hostname>` from inside the network. A private IP means DNS is fine; a public IP means DNS is the problem.** Customers with their own DNS servers (very common) also need conditional forwarders to the cloud's private DNS.
- **Egress control.** Enterprises often block all outbound internet traffic except an allow-list. List every external dependency your system needs (package mirrors, model endpoints, telemetry) *before* the pilot, and request firewall rules early. Anything unlisted fails at the worst moment.
- **Corporate proxies and TLS inspection.** Many enterprises route outbound traffic through a proxy that decrypts and re-encrypts TLS using the company's own certificate authority. Python then fails with certificate-verification errors, because it doesn't trust the corporate CA. The fix is to add the corporate CA to the trust store your HTTP client uses (environment variables such as `REQUESTS_CA_BUNDLE` or `SSL_CERT_FILE`, depending on the library ⚠ Verify for each library), not to disable verification. Disabling verification in production is a security finding waiting to happen.
- **Hybrid connectivity.** Reaching on-prem systems (such as Sahyadri's claims database) usually goes over a site-to-site VPN or a dedicated link (for example ExpressRoute or Direct Connect), owned by the customer's network team. Their lead times are measured in weeks.

**So what.** Write a "network requirements" table on day one, listing every inbound caller, outbound dependency, private endpoint, DNS name and port, and hand it to the network team. It's the single most effective way to avoid week-6 surprises.

> **Pause and think (1):** Your container can't reach the model service: "connection refused / forbidden." Public network access on the model resource is disabled, and a private endpoint exists. What are your first three checks, in order?

## 6. Model hosting and data residency

**Core idea:** "data stays in India" has to hold for model inference too, and with managed model services that depends on the *deployment type* you choose, so read the provider's current terms rather than assuming.

**Precision. A worked example: Microsoft Foundry.** Microsoft's model platform is now branded **Microsoft Foundry**, with Azure OpenAI models among the "Foundry Models sold by Azure" (as of Nov 2026). Its deployment-types documentation is explicit about where data is processed ([Microsoft Learn](https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/deployment-types), as of Aug 2026):
- **Global** types: "May be processed in any Azure region."
- **Data Zone** types: "The service processes data only within the Microsoft-specified data zone (US, EU, or Asia Pacific (APAC))."
- **Standard and Regional Provisioned** types: "Prompts and responses are processed within the customer-specified Azure geography and might be processed between regions within that geography for operational purposes."
- All types: "Data stored at rest remains in the designated Azure geography."

**What that means for an Indian customer:** a *Data Zone* deployment keeps processing in Asia Pacific, which isn't the same as India. A *Global* deployment may process anywhere. If the requirement is processing inside India, you need a **Standard (regional)** or **Regional Provisioned** deployment in an Indian region, *and* the model you want must be available there. In Microsoft's region-availability tables read this session (updated Oct 2026), **South India** (`southindia`) appeared for some models and deployment types. **Central India did not appear** in the parts we could read ⚠ Verify model by model on the live page before committing.

**A documentation inconsistency worth knowing about.** The region-availability page describes Standard/Regional processing as happening "in the region associated with your deployment," while the deployment-types page says "within Azure geography," possibly between regions. For a regulated customer, that difference matters. **Get the provider's written confirmation, and compliance sign-off, for the exact deployment type.** Don't settle it by reading one page.

**Data use and retention.** Microsoft's data-privacy page states that prompts, completions, embeddings and training data "are NOT used by providers of Models sold by Azure to improve their models or services," and that "the models are stateless." When abuse monitoring is on, prompts and generated content may be stored in the geography of the customer's resource. The page also notes a change: for models made available on or after 1 November 2026, "Modified Abuse Monitoring will no longer be available, beginning on a future date to be announced" ([Microsoft Learn](https://learn.microsoft.com/en-us/azure/ai-foundry/responsible-ai/openai/data-privacy), changelog Nov 2026). Abuse-monitoring storage is exactly the kind of detail a compliance officer will ask about.

**The general rule for any provider** (AWS Bedrock, Google Vertex AI, model vendors' own APIs): for the exact model, region and deployment type, find out (1) where inference happens, (2) what is stored, where, and for how long, (3) whether data is used for training, and (4) what contractual commitments back these answers. Record the answers with source links and dates in your compliance pack (Chapter 33).

**So what.** Data residency can *decide your model choice*. If your preferred model isn't available under a compliant deployment type in the required region, you choose a different model, or a self-hosted one (Chapter 20). Discover this in week 1, not week 8.

> **Common misconception:** "We're using the provider's India region, so data stays in India." → The region where you *create the resource* and the place where *inference is processed* can differ by deployment type. Check the deployment type's processing location, not just the resource's region.

## 7. Infrastructure as code

**Core idea:** declare all infrastructure in versioned code, so environments are reproducible, changes are reviewable, and handover is a repository, not a wiki page.

**Precision.** Terraform describes itself as "an infrastructure as code tool that lets you build, change, and version cloud and on-prem resources safely and efficiently" ([HashiCorp](https://developer.hashicorp.com/terraform/intro)). OpenTofu is "a reliable, flexible, community-driven infrastructure as code tool under the Linux Foundation's stewardship" that "serves as a drop-in replacement for Terraform" ([OpenTofu](https://opentofu.org/)). Some organisations standardise on one for licensing reasons; use whichever the customer has chosen. Cloud-native alternatives include Bicep (Azure), CloudFormation/CDK (AWS) and Pulumi.

The core of the private-endpoint pattern from §5, as Terraform (validated with Terraform 1.15.6 and the azurerm provider 4.81.0 in this session):

```hcl
resource "azurerm_cognitive_account" "openai" {
  name                          = "${var.prefix}-aoai"
  location                      = var.location            # e.g. "southindia": verify model availability
  resource_group_name           = azurerm_resource_group.rg.name
  kind                          = "OpenAI"
  sku_name                      = "S0"
  custom_subdomain_name         = "${var.prefix}-aoai"
  public_network_access_enabled = false                   # reachable only via the private endpoint
}

resource "azurerm_private_endpoint" "openai" {
  name                = "${var.prefix}-aoai-pe"
  location            = var.location
  resource_group_name = azurerm_resource_group.rg.name
  subnet_id           = azurerm_subnet.private_endpoints.id
  private_service_connection {
    name                           = "aoai"
    private_connection_resource_id = azurerm_cognitive_account.openai.id
    subresource_names              = ["account"]
    is_manual_connection           = false
  }
  private_dns_zone_group {                                 # the step teams forget
    name                 = "openai"
    private_dns_zone_ids = [azurerm_private_dns_zone.openai.id]
  }
}
```

(The full file also declares the resource group, VNet, subnet, the private DNS zone `privatelink.openai.azure.com` and its VNet link.)

**Two honest notes from testing.** First, `terraform fmt -check` failed on our first draft. The formatter realigns `=` signs and comments, so run `terraform fmt` before committing, and enforce it in CI. Second, `terraform validate` passing means the *syntax and schema* are valid. It does **not** prove that values such as the private DNS zone name or subresource name are what Azure expects. Check those against Microsoft's private-endpoint DNS documentation ⚠ Verify, and prove them with a real `plan` and `apply` in a non-production subscription.

**Practices that matter in customer environments:**
- **Remote state with locking** (for example in the customer's storage account), never on a laptop. **State files can contain secrets**, so restrict access to them.
- **`plan` as change control:** post the `terraform plan` output in the pull request, so reviewers (and the customer's change board) see exactly what will change.
- **Modules** for repeated patterns (a private-endpoint module), and **variables per environment**.
- **No manual console changes** in managed environments. Drift makes the code lie.

## 8. CI/CD without stored secrets

**Core idea:** build once, test, then promote *the same artifact* through environments with approvals, authenticating to the cloud with short-lived tokens instead of stored keys.

```mermaid
flowchart LR
  PR["Pull request"] --> CI["CI: lint, type-check,<br/>unit tests, image build,<br/>image scan, terraform plan"]
  CI --> EV["Eval gate<br/>Ch 27 and 32"]
  EV --> DEV["Deploy to dev"]
  DEV --> STG["Deploy to staging<br/>smoke tests"]
  STG --> AP{"Approval<br/>customer change board"}
  AP --> PRD["Deploy to production<br/>same image digest"]
```

**Precision.** GitHub's documentation explains that OpenID Connect "allows your workflows to exchange short-lived tokens directly from your cloud provider," so "you won't need to duplicate your cloud credentials as long-lived GitHub secrets." The provider issues "a short-lived access token that is only valid for a single job, and then automatically expires" ([GitHub Docs](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)). Azure (federated credentials on a managed identity or app registration), AWS (IAM roles for OIDC) and Google Cloud (Workload Identity Federation) all support this pattern. Azure DevOps and GitLab have equivalents.

**Pipeline rules:**
- **Promote the image digest**, not a rebuilt image. What you tested is what you ship.
- **Gate on evals** for prompt and model changes (Chapter 32), not just on unit tests.
- **Use environment-level approvals** that mirror the customer's change process. Production deploys often need a named approver and a change ticket.
- **Keep the pipeline in the customer's system** if they require it. Many regulated customers want builds inside their own CI.

## 9. Secrets and identity: aim for no keys at all

**Core idea:** the best secret is one that doesn't exist. Use managed identities wherever the platform supports them, and a key vault for everything else.

- **Managed identities / workload identities:** the service authenticates to the model service, storage or database with an identity the cloud manages, with no keys in config at all. This is often the security team's preferred pattern.
- **Key vaults** (Azure Key Vault, AWS Secrets Manager, Google Secret Manager) for anything that must remain a secret, such as third-party API keys. They're accessed via a private endpoint, with access logged.
- **Rotation:** know how every remaining secret is rotated, and test the rotation before production.
- **Least privilege:** the AI service's identity gets only the roles it needs, for example "can call the model deployment" but not "can create deployments."

Chapter 05's rule still holds: config comes from the environment, secrets never live in code, images or logs. This section is about *where* the environment gets them from.

## 10. Environments

**Core idea:** separate dev, staging and production properly, keep them as similar as possible, and keep real personal data out of non-production.

| Environment | Purpose | Data | Access |
|---|---|---|---|
| **Dev** | Build and experiment | Synthetic or masked (Chapter 07) | The engineering team |
| **Staging / UAT** | Pre-production testing and user acceptance | Masked production-like data, if compliance approves | Engineers, testers, pilot users for acceptance |
| **Production** | Real users | Real data | Tightly controlled; break-glass procedures |

Separate subscriptions or accounts per environment are common in enterprises, and they make access boundaries clear. Keep infrastructure identical across environments through IaC variables, so a bug found in staging is the same bug as in production.

## Decisions and trade-offs

| Decision | Option A | Option B | Pick A when | Pick B when | Cost of a wrong pick |
|---|---|---|---|---|---|
| Deployment model | **Customer cloud** | Vendor SaaS | Regulated data; residency or isolation requirements | Low-sensitivity data; speed matters most | SaaS fails the security review; customer cloud slows a low-risk pilot |
| Runtime platform | **Managed container platform** | Kubernetes | Most AI services; small team | The customer runs Kubernetes with a platform team; complex or GPU workloads | Kubernetes overhead with no one to run it; or hitting platform limits |
| Model deployment type | **Regional / Standard** | Global / Data Zone | Processing must stay in a specific geography | Residency allows it, and you need capacity or price benefits | Non-compliant data flows; or unnecessary capacity limits |
| Cloud auth from CI | **OIDC federation** | Stored keys | Always where supported | Legacy CI without OIDC (then short-lived, scoped, rotated keys) | Leaked long-lived keys |
| Service auth | **Managed identity** | Keys in a vault | The platform supports it | A third-party service needs an API key | Key sprawl and rotation burden |
| IaC tool | **The customer's standard** | Your preference | Always, if one exists | Greenfield, with the customer's agreement | Unmaintainable infrastructure after handover |
| Egress | **Allow-list** | Open internet | Enterprise production | Isolated dev sandboxes only | Data exfiltration risk; failed security review |

## Sahyadri Mutual: no public endpoints

*Everything about Sahyadri Mutual, its people and its numbers is fictional.*

Week 3. Vikram Rao (CISO) sends his requirements as a one-page list: everything in Sahyadri's Azure tenant; **processing in India**; no public endpoints; no long-lived keys; images scanned by Sahyadri's scanner; deploys through Sahyadri's Azure DevOps, with production changes approved by the change advisory board.

Your design responds point by point:
- **Model deployment:** a **Standard (regional) deployment in South India**. Data Zone (APAC) and Global types are ruled out by the processing requirement. You find that one model you'd hoped to use isn't available as a regional deployment in South India, so model selection (Chapter 12) chooses among those that are. You record the provider's data-processing terms for the chosen deployment type, with links and dates, for Farah (compliance), and you ask Microsoft for written confirmation of the in-geography processing wording, because the two documentation pages disagree.
- **Networking:** a VNet with private endpoints for the model service, Key Vault, storage and the search index. Private DNS zones are linked to the VNet, and conditional forwarders are added on Sahyadri's on-prem DNS servers, so the claims portal (Chapter 06) resolves the API privately. The existing site-to-site VPN connects to the on-prem claims replica (Chapter 07).
- **Identity:** a managed identity for the AI service; no model keys anywhere. The pipeline uses federated credentials (OIDC) from Azure DevOps.
- **Containers:** multi-stage, non-root images pinned by digest, pushed to Sahyadri's private registry, scanned in the pipeline.

**The day it broke.** Week 4, the first deployment to dev: the service can't reach the model. The logs show "403 Public access is disabled." You run `nslookup` from inside the container and the model hostname resolves to a **public** IP. The private DNS zone exists, but Sahyadri's containers use the **corporate DNS servers**, which have no conditional forwarder for `privatelink.openai.azure.com`. A ten-minute fix by Sahyadri's network team, once you can show them the exact lookup. The next day, pip installs fail with certificate errors: the corporate proxy inspects TLS. You add Sahyadri's root CA to the image's trust bundle instead of disabling verification, and you document both fixes in the runbook.

At the security review, Vikram's team asks how the model is reached. You show the Terraform with `public_network_access_enabled = false`, the private endpoint, and the `nslookup` output from inside the network. They move to the next question.

## Build spec: Deploy the API privately

- **Goal:** take Chapter 06's API and deploy it into a cloud account with private networking, infrastructure as code and keyless CI/CD.
- **Stack:** Docker; Terraform or OpenTofu; one cloud you can access (Azure, AWS or GCP free or trial tiers); GitHub Actions (or Azure DevOps/GitLab) with OIDC; the cloud's managed container platform; its key vault and private networking.
- **Inputs:** your Chapter 06 service, using `FakeLLM` or a real model you're permitted to use.
- **Requirements:**
  1. A multi-stage, non-root Dockerfile with `.dockerignore`, the base image pinned by digest, and an image scan in CI.
  2. IaC for: a network with subnets, the container platform (internal ingress where possible), a key vault, a private endpoint and private DNS for at least one service (the model service, storage or key vault), and remote state with locking.
  3. CI: lint → type-check → tests → build → scan → `terraform plan`, with the plan posted to the PR. CD: deploy the same image digest to dev, then staging, with a manual approval for "prod".
  4. Cloud auth from CI via OIDC only. Prove there are no cloud secrets in the repository or CI settings.
  5. The service authenticates to the key vault or model with a managed or workload identity.
  6. A one-page network-requirements table (inbound, outbound, private endpoints, DNS names, ports).
- **Acceptance criteria:**
  - [ ] `docker run … whoami` prints a non-root user; record the image size in your README
  - [ ] From inside the network, `nslookup` of the private service resolves to a **private IP** (paste the output)
  - [ ] From outside the network, the private service is unreachable (paste the failed request)
  - [ ] The CI logs show OIDC token exchange, and there are no long-lived cloud credentials anywhere (screenshot of CI settings)
  - [ ] `terraform fmt -check` and `validate` pass in CI; `plan` output appears on PRs
  - [ ] Teardown: `terraform destroy` removes everything (avoid surprise bills; record what it cost to run)
- **Stretch:** simulate a TLS-inspecting proxy (for example mitmproxy in a sandbox), reproduce the certificate failure, and fix it by adding the CA to the trust store. Document the steps as a runbook entry.

**Hand this to your coding agent:**
```text
In my repo `qa-api`, add: (1) a multi-stage Dockerfile (python:3.12-slim pinned by digest; build stage creates /opt/venv
and installs requirements; runtime stage copies the venv and app, creates uid 10001 user, USER appuser) and a
.dockerignore excluding .git, .env, tests, caches. (2) infra/ Terraform for <CLOUD>: network + subnets, managed container
app with internal ingress, key vault with public access disabled, a private endpoint + private DNS zone + VNet link for the
key vault, a user-assigned managed identity with only "secrets get" on the vault, remote state backend with locking;
variables per environment (dev, staging, prod). (3) .github/workflows/ci.yml: on PR run ruff, mypy, pytest, docker build,
trivy image scan, terraform fmt -check, validate and plan (post plan as PR comment); on main, push image, deploy the same
digest to dev then staging, and require a manual environment approval for prod. Use OIDC federation for cloud login
(permissions: id-token: write); no stored cloud secrets. Add docs/network-requirements.md and docs/runbook.md sections
for DNS and TLS-proxy troubleshooting.
```

## Mental game

Deployment work is where you're most dependent on other people: network teams, security teams, change boards. That can feel slow and frustrating. Reframe it: those people are protecting a business that trusted you with its data. Arrive with a clear design, precise requests ("please add a conditional forwarder for this zone"), and evidence when something breaks (the `nslookup` output). They'll start treating you as a colleague rather than a risk. That relationship is often what makes the difference between a three-week deployment and a three-month one.

## Interview corner

1. **"The customer won't let data leave their VPC. How do you deploy?"**
   *Testing:* enterprise deployment design.
   *Outline:* deploy in the customer's cloud account; models from their provider in a compliant region and deployment type (or self-hosted if none qualifies); private endpoints with private DNS; an egress allow-list; managed identities; images in their registry; IaC and CI in their systems; an observability store that also stays inside. Mention the residency check on the deployment type.

2. **"Your service can't reach a cloud service behind a private endpoint. Debug it."**
   *Testing:* a methodical network debugging approach.
   *Outline:* `nslookup` from inside the workload (public IP → a DNS problem: the private zone, its VNet link, or custom DNS forwarders); then `nc`/`curl` to the private IP and port (network security groups, firewalls, routes); then the service's network access settings and the identity's permissions; read the exact error code.

3. **"Kubernetes or a managed container platform for an AI API?"**
   *Testing:* pragmatism.
   *Outline:* the default is the simplest platform the customer supports. Kubernetes fits when they already run it with a platform team, or when the system needs its flexibility (GPU pools, many services). Mention probes, and never tying liveness to the LLM provider.

4. **"How do you make CI/CD deploy to the cloud without storing credentials?"**
   *Testing:* modern security practice.
   *Outline:* OIDC federation: the CI job gets a short-lived token, valid for a single job, from a federated identity scoped to that repository, branch or environment. No stored cloud secrets. Least-privilege roles. Promote the same image digest across environments, with approvals.

5. **"How do you make a container image production-ready?"**
   *Testing:* container hygiene.
   *Outline:* multi-stage build; minimal base pinned by digest; non-root user; `.dockerignore`; no secrets in layers; vulnerability scanning; a read-only filesystem where possible; a private registry; measured image size; separate model weights from code images.

6. **"A customer says their data must stay in India. What do you check about the LLM?"**
   *Testing:* residency depth.
   *Outline:* the model's availability in an Indian region *and* the deployment type's processing location (regional vs data-zone vs global); what's stored (abuse monitoring, logs), where and for how long; training-use terms; contractual commitments. Get written confirmation and compliance sign-off; fall back to other models or self-hosting if needed.

## Checklist

- [ ] I can compare the five deployment models and their effect on model choice and operations.
- [ ] I've built a multi-stage, non-root image and measured its size.
- [ ] I can explain why private DNS is required for private endpoints, and debug it with `nslookup`.
- [ ] I know how corporate TLS inspection breaks Python HTTP clients, and the right fix.
- [ ] I can explain how a model deployment type affects where inference is processed.
- [ ] My infrastructure is in IaC with remote, locked state, and `plan` is reviewed in PRs.
- [ ] My CI authenticates to the cloud with OIDC, with no stored keys.
- [ ] I've written a network-requirements table for a deployment.

## Key takeaways

- **Settle the deployment model early.** It decides data control, operations and which models you can use.
- **Containers: multi-stage, non-root, pinned, scanned, in the customer's registry.** No secrets in images.
- **Use the simplest platform the customer already runs.** Kubernetes only when it's justified and supported.
- **Most deployment failures are networking failures.** Private endpoints need private DNS, egress needs allow-lists, and TLS-inspecting proxies need the corporate CA.
- **Data residency is a property of the model *deployment type*, not just the resource region.** Read the provider's current terms and get written confirmation.
- **Infrastructure as code with reviewed plans and locked remote state**; CI/CD with **OIDC and no stored secrets**; **managed identities** instead of keys.
- **Hand over infrastructure as a repository and a runbook**, not tribal knowledge.

## Answers to "Pause and think"

**(1) The model service is unreachable via its private endpoint.** First, **DNS:** from inside the container, does the service hostname resolve to the private endpoint's IP? A public IP means the private DNS zone is missing, not linked to the VNet, or the workload uses custom DNS servers without a forwarder. Second, **network path:** can you connect to the private IP on port 443 (network security group rules, firewall, routing, the subnet's policies)? Third, **identity and permissions:** does the workload's managed identity have the right role on the model resource? A 401 or 403 after DNS and the network are fine usually points here.

## What's next

Chapter 09 connects the deployed system to the places where enterprise work happens: single sign-on, permission-aware retrieval, SharePoint and other enterprise systems, legacy applications without APIs, and front ends inside tools such as Teams.

## Sources

- [Docker docs, "Building best practices"](https://docs.docker.com/build/building/best-practices/): multi-stage builds, the non-root USER, `.dockerignore`, mutable tags and digest pinning. Read this session.
- [Kubernetes docs, "Liveness, Readiness, and Startup Probes"](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/): probe definitions. Read this session; the definitions came from a summary of the page ⚠ Verify exact wording.
- [Kubernetes releases](https://kubernetes.io/releases/): latest release 1.37.2 (13 Oct 2026). Read this session.
- [Microsoft Learn, "What is a private endpoint?"](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-overview): the private endpoint definition. Read this session (updated Nov 2026).
- [Microsoft Learn, Foundry deployment types](https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/deployment-types): Global, Data Zone (US, EU, APAC) and Standard/Regional processing locations; data at rest in the designated geography. Read this session (Aug 2026; served from /azure/foundry/foundry-models/concepts/deployment-types).
- [Microsoft Learn, Foundry Models region availability](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure-region-availability): `southindia` columns in Asia Pacific tables; no Central India found in the portion read; the Standard/Regional wording that differs from the deployment-types page. Read this session (updated Oct 2026); part of the page came from a summary ⚠ Verify per model.
- [Microsoft Learn, "Data, privacy, and security for Azure OpenAI"](https://learn.microsoft.com/en-us/azure/ai-foundry/responsible-ai/openai/data-privacy): no training on customer prompts or completions; stateless models; processing within geography except Global and Data Zone; abuse-monitoring storage; the Nov 2026 Modified Abuse Monitoring change. Read this session.
- [AWS docs, "Use interface VPC endpoints (AWS PrivateLink)" for Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/vpc-interface-endpoints.html): private connectivity to Bedrock without internet, NAT or VPN. Read this session.
- [Google Cloud docs, "VPC Service Controls with Vertex AI"](https://cloud.google.com/vertex-ai/docs/general/vpc-service-controls): service perimeters for Vertex AI. ⚠ unverified link: the redirect target couldn't be fetched this session.
- [HashiCorp, "What is Terraform?"](https://developer.hashicorp.com/terraform/intro): Terraform's self-description. Read this session.
- [OpenTofu](https://opentofu.org/): OpenTofu's self-description; drop-in replacement for Terraform. Read this session.
- [GitHub Docs, "About security hardening with OpenID Connect"](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect): short-lived tokens; no long-lived cloud secrets in GitHub; tokens valid for a single job. Read this session.
- **Verification in this session:** the Dockerfile was built with Docker 29.9.3 (image 247 MB; `whoami` → `appuser`; a streamed request returned `200 text/event-stream` with `x-accel-buffering: no`). The Terraform configuration passed `terraform fmt -check` (after one `terraform fmt`) and `terraform validate` with Terraform 1.15.6 and azurerm 4.81.0; it was **not** applied to a real subscription. The CI pipeline and OIDC setup weren't run.
