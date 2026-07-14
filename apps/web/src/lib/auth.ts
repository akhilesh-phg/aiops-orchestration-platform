const KEYCLOAK_URL = process.env.NEXT_PUBLIC_KEYCLOAK_URL ?? "http://localhost:8080";
const KEYCLOAK_REALM = process.env.NEXT_PUBLIC_KEYCLOAK_REALM ?? "aiops";
const KEYCLOAK_CLIENT_ID = process.env.NEXT_PUBLIC_KEYCLOAK_CLIENT_ID ?? "aiops-web";

export function getKeycloakIssuer(): string {
  return `${KEYCLOAK_URL}/realms/${KEYCLOAK_REALM}`;
}

export function getKeycloakLoginUrl(redirectUri: string): string {
  const params = new URLSearchParams({
    client_id: KEYCLOAK_CLIENT_ID,
    redirect_uri: redirectUri,
    response_type: "code",
    scope: "openid profile email",
  });
  return `${getKeycloakIssuer()}/protocol/openid-connect/auth?${params}`;
}

export function getKeycloakSsoUrl(redirectUri: string): string {
  return getKeycloakLoginUrl(redirectUri);
}

export function getKeycloakForgotPasswordUrl(): string {
  return `${getKeycloakIssuer()}/login-actions/reset-credentials?client_id=${KEYCLOAK_CLIENT_ID}`;
}

export function getKeycloakLogoutUrl(redirectUri: string, idTokenHint?: string): string {
  const params = new URLSearchParams({
    client_id: KEYCLOAK_CLIENT_ID,
    post_logout_redirect_uri: redirectUri,
  });
  if (idTokenHint) params.set("id_token_hint", idTokenHint);
  return `${getKeycloakIssuer()}/protocol/openid-connect/logout?${params}`;
}

export function isSsoEnabled(): boolean {
  return process.env.NEXT_PUBLIC_SSO_ENABLED === "true";
}
