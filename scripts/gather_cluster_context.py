#!/usr/bin/env python3
"""
Cluster Context Gathering Script

This script gathers initial cluster context information including:
- Node information and health status
- Pod status across namespaces
- Resource usage (CPU, Memory)
- Service endpoints
- Persistent volumes
- ConfigMaps and Secrets (metadata only)
- Network policies
- Events

The output can be uploaded to the RAG system to provide context for incident investigation.
"""

import subprocess
import json
import sys
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional


class ClusterContextGatherer:
    """Gathers comprehensive cluster context information."""
    
    def __init__(self, namespace: Optional[str] = None, output_format: str = "json"):
        self.namespace = namespace
        self.output_format = output_format
        self.context = {
            "timestamp": datetime.utcnow().isoformat(),
            "cluster_info": {},
            "nodes": [],
            "namespaces": [],
            "pods": [],
            "services": [],
            "deployments": [],
            "statefulsets": [],
            "configmaps": [],
            "pvcs": [],
            "events": [],
            "resource_quotas": [],
            "network_policies": []
        }
    
    def run_kubectl(self, args: List[str]) -> Optional[Dict]:
        """Run kubectl command and return JSON output."""
        try:
            cmd = ["kubectl"] + args + ["-o", "json"]
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                return json.loads(result.stdout)
            else:
                print(f"Warning: kubectl command failed: {' '.join(cmd)}", file=sys.stderr)
                print(f"Error: {result.stderr}", file=sys.stderr)
                return None
        except subprocess.TimeoutExpired:
            print(f"Warning: kubectl command timed out: {' '.join(cmd)}", file=sys.stderr)
            return None
        except Exception as e:
            print(f"Error running kubectl: {e}", file=sys.stderr)
            return None
    
    def check_kubectl_available(self) -> bool:
        """Check if kubectl is available and configured."""
        try:
            result = subprocess.run(
                ["kubectl", "version", "--client"],
                capture_output=True,
                timeout=5
            )
            return result.returncode == 0
        except:
            return False
    
    def gather_cluster_info(self):
        """Gather basic cluster information."""
        print("Gathering cluster info...")
        cluster_version = self.run_kubectl(["version", "--short"])
        
        if cluster_version:
            self.context["cluster_info"] = {
                "version": cluster_version,
                "gathered_at": datetime.utcnow().isoformat()
            }
    
    def gather_nodes(self):
        """Gather node information."""
        print("Gathering node information...")
        nodes = self.run_kubectl(["get", "nodes"])
        
        if nodes and "items" in nodes:
            for node in nodes["items"]:
                node_info = {
                    "name": node["metadata"]["name"],
                    "status": node["status"]["conditions"][-1]["type"] if "conditions" in node["status"] else "Unknown",
                    "roles": node["metadata"].get("labels", {}).get("node-role.kubernetes.io/master", "worker"),
                    "kubelet_version": node["status"]["nodeInfo"]["kubeletVersion"],
                    "os": node["status"]["nodeInfo"]["osImage"],
                    "capacity": node["status"]["capacity"],
                    "allocatable": node["status"]["allocatable"]
                }
                self.context["nodes"].append(node_info)
    
    def gather_namespaces(self):
        """Gather namespace information."""
        print("Gathering namespaces...")
        namespaces = self.run_kubectl(["get", "namespaces"])
        
        if namespaces and "items" in namespaces:
            for ns in namespaces["items"]:
                self.context["namespaces"].append({
                    "name": ns["metadata"]["name"],
                    "status": ns["status"]["phase"],
                    "created": ns["metadata"]["creationTimestamp"]
                })
    
    def gather_pods(self):
        """Gather pod information."""
        print("Gathering pod information...")
        
        cmd = ["get", "pods", "--all-namespaces"]
        if self.namespace:
            cmd = ["get", "pods", "-n", self.namespace]
        
        pods = self.run_kubectl(cmd)
        
        if pods and "items" in pods:
            for pod in pods["items"]:
                pod_info = {
                    "name": pod["metadata"]["name"],
                    "namespace": pod["metadata"]["namespace"],
                    "status": pod["status"]["phase"],
                    "restarts": sum(c.get("restartCount", 0) for c in pod["status"].get("containerStatuses", [])),
                    "node": pod["spec"].get("nodeName", "Unknown"),
                    "created": pod["metadata"]["creationTimestamp"],
                    "labels": pod["metadata"].get("labels", {})
                }
                
                # Add container status details
                if "containerStatuses" in pod["status"]:
                    pod_info["containers"] = [
                        {
                            "name": c["name"],
                            "ready": c["ready"],
                            "restart_count": c["restartCount"],
                            "state": list(c["state"].keys())[0] if c.get("state") else "unknown"
                        }
                        for c in pod["status"]["containerStatuses"]
                    ]
                
                self.context["pods"].append(pod_info)
    
    def gather_services(self):
        """Gather service information."""
        print("Gathering services...")
        
        cmd = ["get", "services", "--all-namespaces"]
        if self.namespace:
            cmd = ["get", "services", "-n", self.namespace]
        
        services = self.run_kubectl(cmd)
        
        if services and "items" in services:
            for svc in services["items"]:
                self.context["services"].append({
                    "name": svc["metadata"]["name"],
                    "namespace": svc["metadata"]["namespace"],
                    "type": svc["spec"]["type"],
                    "cluster_ip": svc["spec"].get("clusterIP", "None"),
                    "ports": svc["spec"].get("ports", []),
                    "selector": svc["spec"].get("selector", {})
                })
    
    def gather_deployments(self):
        """Gather deployment information."""
        print("Gathering deployments...")
        
        cmd = ["get", "deployments", "--all-namespaces"]
        if self.namespace:
            cmd = ["get", "deployments", "-n", self.namespace]
        
        deployments = self.run_kubectl(cmd)
        
        if deployments and "items" in deployments:
            for deploy in deployments["items"]:
                self.context["deployments"].append({
                    "name": deploy["metadata"]["name"],
                    "namespace": deploy["metadata"]["namespace"],
                    "replicas": deploy["spec"]["replicas"],
                    "ready_replicas": deploy["status"].get("readyReplicas", 0),
                    "available_replicas": deploy["status"].get("availableReplicas", 0),
                    "image": deploy["spec"]["template"]["spec"]["containers"][0]["image"]
                })
    
    def gather_statefulsets(self):
        """Gather statefulset information."""
        print("Gathering statefulsets...")
        
        cmd = ["get", "statefulsets", "--all-namespaces"]
        if self.namespace:
            cmd = ["get", "statefulsets", "-n", self.namespace]
        
        statefulsets = self.run_kubectl(cmd)
        
        if statefulsets and "items" in statefulsets:
            for sts in statefulsets["items"]:
                self.context["statefulsets"].append({
                    "name": sts["metadata"]["name"],
                    "namespace": sts["metadata"]["namespace"],
                    "replicas": sts["spec"]["replicas"],
                    "ready_replicas": sts["status"].get("readyReplicas", 0)
                })
    
    def gather_configmaps(self):
        """Gather configmap information (metadata only, not data)."""
        print("Gathering configmaps...")
        
        cmd = ["get", "configmaps", "--all-namespaces"]
        if self.namespace:
            cmd = ["get", "configmaps", "-n", self.namespace]
        
        configmaps = self.run_kubectl(cmd)
        
        if configmaps and "items" in configmaps:
            for cm in configmaps["items"]:
                self.context["configmaps"].append({
                    "name": cm["metadata"]["name"],
                    "namespace": cm["metadata"]["namespace"],
                    "data_keys": list(cm.get("data", {}).keys()) if "data" in cm else []
                })
    
    def gather_pvcs(self):
        """Gather persistent volume claim information."""
        print("Gathering PVCs...")
        
        cmd = ["get", "pvc", "--all-namespaces"]
        if self.namespace:
            cmd = ["get", "pvc", "-n", self.namespace]
        
        pvcs = self.run_kubectl(cmd)
        
        if pvcs and "items" in pvcs:
            for pvc in pvcs["items"]:
                self.context["pvcs"].append({
                    "name": pvc["metadata"]["name"],
                    "namespace": pvc["metadata"]["namespace"],
                    "status": pvc["status"]["phase"],
                    "volume": pvc["spec"].get("volumeName", ""),
                    "storage_class": pvc["spec"].get("storageClassName", ""),
                    "capacity": pvc["status"].get("capacity", {})
                })
    
    def gather_events(self, max_events: int = 100):
        """Gather recent cluster events."""
        print("Gathering recent events...")
        
        cmd = ["get", "events", "--all-namespaces", "--sort-by=.lastTimestamp"]
        if self.namespace:
            cmd = ["get", "events", "-n", self.namespace, "--sort-by=.lastTimestamp"]
        
        events = self.run_kubectl(cmd)
        
        if events and "items" in events:
            # Get most recent events
            for event in events["items"][-max_events:]:
                self.context["events"].append({
                    "type": event.get("type", "Normal"),
                    "reason": event.get("reason", ""),
                    "message": event.get("message", ""),
                    "namespace": event["metadata"]["namespace"],
                    "involved_object": {
                        "kind": event["involvedObject"]["kind"],
                        "name": event["involvedObject"]["name"]
                    },
                    "first_timestamp": event.get("firstTimestamp", ""),
                    "last_timestamp": event.get("lastTimestamp", ""),
                    "count": event.get("count", 1)
                })
    
    def gather_all(self):
        """Gather all cluster context information."""
        print("Starting cluster context gathering...")
        print("=" * 60)
        
        if not self.check_kubectl_available():
            print("ERROR: kubectl is not available or not configured", file=sys.stderr)
            print("Please ensure kubectl is installed and configured to access your cluster", file=sys.stderr)
            sys.exit(1)
        
        self.gather_cluster_info()
        self.gather_nodes()
        self.gather_namespaces()
        self.gather_pods()
        self.gather_services()
        self.gather_deployments()
        self.gather_statefulsets()
        self.gather_configmaps()
        self.gather_pvcs()
        self.gather_events()
        
        print("=" * 60)
        print("Context gathering complete!")
        
        return self.context
    
    def save_to_file(self, filepath: str):
        """Save context to a file."""
        output_path = Path(filepath)
        
        if self.output_format == "json":
            with open(output_path, 'w') as f:
                json.dump(self.context, f, indent=2)
        elif self.output_format == "text":
            with open(output_path, 'w') as f:
                f.write(self.format_as_text())
        
        print(f"\nCluster context saved to: {output_path}")
        print(f"File size: {output_path.stat().st_size / 1024:.2f} KB")
    
    def format_as_text(self) -> str:
        """Format context as human-readable text."""
        lines = []
        lines.append("=" * 80)
        lines.append("CLUSTER CONTEXT REPORT")
        lines.append(f"Generated: {self.context['timestamp']}")
        lines.append("=" * 80)
        lines.append("")
        
        # Cluster Info
        lines.append("CLUSTER INFORMATION")
        lines.append("-" * 80)
        lines.append(f"Gathered at: {self.context['cluster_info'].get('gathered_at', 'N/A')}")
        lines.append("")
        
        # Nodes
        lines.append(f"NODES ({len(self.context['nodes'])})")
        lines.append("-" * 80)
        for node in self.context['nodes']:
            lines.append(f"  Name: {node['name']}")
            lines.append(f"  Status: {node['status']}")
            lines.append(f"  CPU: {node['capacity'].get('cpu', 'N/A')}")
            lines.append(f"  Memory: {node['capacity'].get('memory', 'N/A')}")
            lines.append("")
        
        # Namespaces
        lines.append(f"NAMESPACES ({len(self.context['namespaces'])})")
        lines.append("-" * 80)
        for ns in self.context['namespaces']:
            lines.append(f"  {ns['name']} ({ns['status']})")
        lines.append("")
        
        # Pods
        lines.append(f"PODS ({len(self.context['pods'])})")
        lines.append("-" * 80)
        running = sum(1 for p in self.context['pods'] if p['status'] == 'Running')
        failed = sum(1 for p in self.context['pods'] if p['status'] == 'Failed')
        pending = sum(1 for p in self.context['pods'] if p['status'] == 'Pending')
        lines.append(f"  Running: {running}, Failed: {failed}, Pending: {pending}")
        lines.append("")
        
        # Services
        lines.append(f"SERVICES ({len(self.context['services'])})")
        lines.append("-" * 80)
        for svc in self.context['services'][:10]:  # Show first 10
            lines.append(f"  {svc['namespace']}/{svc['name']} - Type: {svc['type']}")
        lines.append("")
        
        # Recent Events
        lines.append(f"RECENT EVENTS ({len(self.context['events'])})")
        lines.append("-" * 80)
        warning_events = [e for e in self.context['events'] if e['type'] == 'Warning']
        lines.append(f"  Warning Events: {len(warning_events)}")
        for event in warning_events[-10:]:  # Show last 10 warnings
            lines.append(f"  [{event['last_timestamp']}] {event['reason']}: {event['message'][:80]}")
        lines.append("")
        
        lines.append("=" * 80)
        lines.append("END OF REPORT")
        lines.append("=" * 80)
        
        return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Gather Kubernetes cluster context for incident investigation"
    )
    parser.add_argument(
        "-n", "--namespace",
        help="Limit context to specific namespace (default: all namespaces)"
    )
    parser.add_argument(
        "-o", "--output",
        required=True,
        help="Output file path"
    )
    parser.add_argument(
        "-f", "--format",
        choices=["json", "text"],
        default="json",
        help="Output format (default: json)"
    )
    
    args = parser.parse_args()
    
    gatherer = ClusterContextGatherer(
        namespace=args.namespace,
        output_format=args.format
    )
    
    context = gatherer.gather_all()
    gatherer.save_to_file(args.output)
    
    # Print summary
    print("\nSummary:")
    print(f"  Nodes: {len(context['nodes'])}")
    print(f"  Namespaces: {len(context['namespaces'])}")
    print(f"  Pods: {len(context['pods'])}")
    print(f"  Services: {len(context['services'])}")
    print(f"  Deployments: {len(context['deployments'])}")
    print(f"  Events: {len(context['events'])}")
    
    print("\nYou can now upload this context file to the LoggiTeck knowledge base")
    print("to provide better incident investigation assistance.")


if __name__ == "__main__":
    main()
