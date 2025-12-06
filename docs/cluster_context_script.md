# Cluster Context Gathering Script

## Purpose

The `gather_cluster_context.py` script collects comprehensive Kubernetes cluster information to provide better context for AI-powered incident investigation. This context helps the LoggiTeck agents understand the cluster state and provide more accurate root cause analysis.

## What It Collects

- **Cluster Information**: Kubernetes version and basic metadata
- **Nodes**: Node status, capacity, and allocatable resources
- **Namespaces**: All namespaces and their status
- **Pods**: Pod status, restart counts, container states
- **Services**: Service types, endpoints, and selectors
- **Deployments**: Replica counts and image versions
- **StatefulSets**: Stateful application status
- **ConfigMaps**: ConfigMap metadata (keys only, not data)
- **PVCs**: Persistent volume claim status and capacity
- **Events**: Recent cluster events (warnings and errors)

## Prerequisites

- `kubectl` installed and configured to access your cluster
- Python 3.7+
- Appropriate cluster permissions to read resources

## Usage

### Basic Usage (All Namespaces)

```bash
# Generate JSON output
python3 gather_cluster_context.py -o cluster_context.json

# Generate human-readable text output
python3 gather_cluster_context.py -o cluster_context.txt -f text
```

### Namespace-Specific Context

```bash
# Gather context for a specific namespace
python3 gather_cluster_context.py -n kube-system -o kube_system_context.json
```

### Full Options

```bash
python3 gather_cluster_context.py \
  --namespace <namespace>     # Optional: limit to specific namespace
  --output <filepath>         # Required: output file path
  --format <json|text>        # Optional: output format (default: json)
```

## Example Workflow

1. **Gather cluster context before an incident**:
   ```bash
   python3 scripts/gather_cluster_context.py -o data/uploads/docs/cluster_baseline.json
   ```

2. **Upload to LoggiTeck knowledge base**:
   - Navigate to the LoggiTeck UI
   - Go to "Global Docs" section
   - Upload the generated `cluster_baseline.json` file
   - The RAG system will index this context

3. **During incident investigation**:
   - The AI agents will automatically reference this cluster context
   - They can compare current state with baseline
   - Provide more informed recommendations

4. **Gather context during an incident**:
   ```bash
   python3 scripts/gather_cluster_context.py -o data/uploads/docs/cluster_incident_$(date +%Y%m%d_%H%M%S).json
   ```

## Output Formats

### JSON Format
Structured data that can be easily uploaded to the RAG system:
```json
{
  "timestamp": "2024-12-04T12:59:47.123456",
  "cluster_info": {...},
  "nodes": [...],
  "pods": [...],
  "services": [...],
  "events": [...]
}
```

### Text Format
Human-readable report format:
```
================================================================================
CLUSTER CONTEXT REPORT
Generated: 2024-12-04T12:59:47.123456
================================================================================

CLUSTER INFORMATION
--------------------------------------------------------------------------------
Gathered at: 2024-12-04T12:59:47.123456

NODES (3)
--------------------------------------------------------------------------------
  Name: master-node-1
  Status: Ready
  CPU: 8
  Memory: 32Gi
  ...
```

## Integration with LoggiTeck

The gathered context can be used in several ways:

1. **Upload to Knowledge Base**: Upload as documentation to RAG system
2. **Include with Incident Reports**: Attach context when starting investigation
3. **Baseline Comparison**: Compare current state with historical baselines
4. **Automated Monitoring**: Run periodically to track cluster changes

## Security Considerations

- The script collects **metadata only** for ConfigMaps and Secrets
- **No sensitive data** (passwords, tokens) is included in the output
- Ensure output files are stored securely
- Review the generated context before uploading to external systems

## Troubleshooting

**kubectl not found**:
```bash
# Install kubectl or ensure it's in your PATH
which kubectl
```

**Permission denied**:
```bash
# Ensure you have read permissions for cluster resources
kubectl auth can-i get pods --all-namespaces
```

**Timeout errors**:
```bash
# Check cluster connectivity
kubectl cluster-info
```

## Examples

### Production Cluster Baseline
```bash
# Gather complete cluster context for production
python3 scripts/gather_cluster_context.py \
  -o data/knowledge_base/prod_cluster_baseline.json \
  -f json

# Upload this to LoggiTeck knowledge base
```

### Namespace-Specific Investigation
```bash
# Gather context for IMS namespace during incident
python3 scripts/gather_cluster_context.py \
  -n ims-core \
  -o data/uploads/investigation/ims_context_$(date +%Y%m%d_%H%M%S).json
```

### Daily Monitoring
```bash
# Create a cron job to gather daily context
0 2 * * * /usr/bin/python3 /path/to/scripts/gather_cluster_context.py -o /path/to/data/daily_context_$(date +\%Y\%m\%d).json
```

## Related Scripts

- `check_gemini_files.py`: Check uploaded files in Gemini File API
- `test_workflow.py`: Test the LangGraph investigation workflow
