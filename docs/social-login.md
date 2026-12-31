# Social login

Users can sign in with Google, GitHub, Bitbucket, or Microsoft (Outlook.com and work accounts). Each provider needs an app registered in your own account there. Set up only the ones you want; a button appears once both of its values are in `.env`.

Open the site at the address in `PUBLIC_URL` (default `http://localhost:5173`). Using `127.0.0.1` instead makes sign-in fail, because browsers treat it as a different site.

| Provider | Where to register | Callback URL |
|---|---|---|
| Google | https://console.cloud.google.com/auth/clients | `http://localhost:5173/api/v1/auth/oauth/google/callback` |
| GitHub | https://github.com/settings/developers | `http://localhost:5173/api/v1/auth/oauth/github/callback` |
| Bitbucket | Workspace settings > OAuth consumers | `http://localhost:5173/api/v1/auth/oauth/bitbucket/callback` |
| Microsoft | https://entra.microsoft.com > App registrations | `http://localhost:5173/api/v1/auth/oauth/microsoft/callback` |

- **Google:** create an OAuth client of type *Web application*. While the app is in testing, add each person's address under *Audience > Test users*.
- **GitHub:** create an *OAuth App*, not a GitHub App.
- **Bitbucket:** tick the *Account: Email* and *Account: Read* permissions. The *Key* is the client ID.
- **Microsoft:** choose *Accounts in any organizational directory and personal Microsoft accounts*, and platform *Web*. Copy the secret's *Value*, not its ID. To allow only your organisation, set `OAUTH_MICROSOFT_TENANT` to its tenant ID.

Put the values in `.env`, then apply them:
```bash
docker compose up -d backend
```

For a deployed site, set `PUBLIC_URL` to its `https://` address and register that callback URL too. On Kubernetes, put the `OAUTH_*` values in a Secret, name it in `backend.envSecret`, and set `PUBLIC_URL` under `backendEnv`.

## How accounts are matched
- Users are recognised by the provider's permanent account ID, not by email.
- If the email already belongs to an account, sign-in is refused. The owner signs in with their password and connects the provider in **Settings**. Joining accounts automatically would be unsafe, because registration does not verify email addresses.
- New accounts follow the registration setting. In production it is closed, so an admin adds each user, who then connects a provider in **Settings**. Where it is open, anyone with an account at an enabled provider can join as a `developer`.
