FROM --platform=linux/amd64 openpolicyagent/opa:0.70.0
COPY policies/opa /policies
CMD ["run", "--server", "--addr", "0.0.0.0:8181", "/policies"]
