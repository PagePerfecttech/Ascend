# Railway Auto-Scaling Configuration Guide

## Overview

This guide provides comprehensive instructions for configuring auto-scaling for the AI SEO Agent SaaS backend on Railway.

## Table of Contents

1. [Auto-Scaling Concepts](#auto-scaling-concepts)
2. [Configure Auto-Scaling Rules](#configure-auto-scaling-rules)
3. [Resource Limits](#resource-limits)
4. [Scaling Policies](#scaling-policies)
5. [Monitoring Scaling Events](#monitoring-scaling-events)
6. [Load Testing](#load-testing)
7. [Troubleshooting](#troubleshooting)

---

## Auto-Scaling Concepts

### Horizontal Scaling

Horizontal scaling adds more instances of the application:

```
Before Scaling:
┌─────────────┐
│ Instance 1  │ (CPU: 80%, Memory: 75%)
└─────────────┘

After Scaling:
┌─────────────┐  ┌─────────────┐
│ Instance 1  │  │ Instance 2  │ (CPU: 40%, Memory: 37%)
└─────────────┘  └─────────────┘
```

### Vertical Scaling

Vertical scaling increases resources per instance:

```
Before Scaling:
┌─────────────────────┐
│ Instance 1          │
│ CPU: 1000m          │
│ Memory: 512Mi       │
└─────────────────────┘

After Scaling:
┌─────────────────────┐
│ Instance 1          │
│ CPU: 2000m          │
│ Memory: 1024Mi      │
└─────────────────────┘
```

### Scaling Metrics

Common metrics for scaling decisions:

- **CPU Usage**: Percentage of CPU being used
- **Memory Usage**: Percentage of memory being used
- **Request Rate**: Number of requests per second
- **Response Time**: Average response time
- **Queue Depth**: Number of pending requests

---

## Configure Auto-Scaling Rules

### Step 1: Access Scaling Settings

1. In Railway dashboard, select your backend service
2. Go to "Settings" tab
3. Scroll to "Scaling" section
4. Click "Configure Scaling"

### Step 2: Set Instance Limits

Configure minimum and maximum instances:

```
Min Instances: 1
Max Instances: 3
```

**Recommendations:**
- Development: Min 1, Max 1
- Staging: Min 1, Max 2
- Production: Min 2, Max 5

### Step 3: Configure CPU Scaling

1. Set CPU threshold: 70%
2. Set scale-up cooldown: 60 seconds
3. Set scale-down cooldown: 300 seconds

**Behavior:**
- When CPU > 70% for 60 seconds → Scale up
- When CPU < 30% for 300 seconds → Scale down

### Step 4: Configure Memory Scaling

1. Set memory threshold: 80%
2. Set scale-up cooldown: 60 seconds
3. Set scale-down cooldown: 300 seconds

**Behavior:**
- When memory > 80% for 60 seconds → Scale up
- When memory < 40% for 300 seconds → Scale down

### Step 5: Configure Request Rate Scaling

1. Set request rate threshold: 1000 req/s
2. Set scale-up cooldown: 30 seconds
3. Set scale-down cooldown: 300 seconds

**Behavior:**
- When requests > 1000/s for 30 seconds → Scale up
- When requests < 500/s for 300 seconds → Scale down

### Step 6: Save Scaling Configuration

1. Review all settings
2. Click "Save"
3. Verify configuration is saved

---

## Resource Limits

### Step 1: Set CPU Limits

1. Go to "Settings" tab
2. Set CPU per instance:
   - Development: 500m (0.5 CPU)
   - Staging: 1000m (1 CPU)
   - Production: 2000m (2 CPU)

### Step 2: Set Memory Limits

1. Go to "Settings" tab
2. Set memory per instance:
   - Development: 256Mi
   - Staging: 512Mi
   - Production: 1024Mi

### Step 3: Set Disk Limits

1. Go to "Settings" tab
2. Set disk space per instance:
   - Development: 1Gi
   - Staging: 5Gi
   - Production: 10Gi

### Step 4: Monitor Resource Usage

```bash
# Check current resource usage
railway logs --service backend --tail 100

# Monitor CPU usage
railway logs --service backend | grep "CPU"

# Monitor memory usage
railway logs --service backend | grep "Memory"
```

### Step 5: Adjust Limits Based on Performance

1. Monitor resource usage over time
2. Identify peak usage patterns
3. Adjust limits accordingly
4. Test with load testing

---

## Scaling Policies

### Step 1: Create Scaling Policy

1. Go to "Settings" tab
2. Click "Add Scaling Policy"
3. Configure policy:
   - **Name**: Descriptive policy name
   - **Metric**: CPU, Memory, or Request Rate
   - **Threshold**: Trigger threshold
   - **Action**: Scale up or scale down
   - **Cooldown**: Time before next scaling

### Step 2: Example Scaling Policies

**Policy 1: CPU-Based Scaling**
```
Name: CPU Scaling
Metric: CPU Usage
Scale Up: When CPU > 70% for 60 seconds
Scale Down: When CPU < 30% for 300 seconds
Cooldown: 60 seconds
```

**Policy 2: Memory-Based Scaling**
```
Name: Memory Scaling
Metric: Memory Usage
Scale Up: When Memory > 80% for 60 seconds
Scale Down: When Memory < 40% for 300 seconds
Cooldown: 60 seconds
```

**Policy 3: Request Rate Scaling**
```
Name: Request Rate Scaling
Metric: Request Rate
Scale Up: When Requests > 1000/s for 30 seconds
Scale Down: When Requests < 500/s for 300 seconds
Cooldown: 30 seconds
```

### Step 3: Priority of Policies

If multiple policies trigger simultaneously:

1. **Priority 1**: Scale up (always prioritize availability)
2. **Priority 2**: Scale down (only if all metrics are low)

### Step 4: Test Scaling Policies

1. Generate load to trigger scaling
2. Monitor scaling events
3. Verify policies work correctly
4. Adjust thresholds if needed

---

## Monitoring Scaling Events

### Step 1: View Scaling History

1. In Railway dashboard, go to "Deployments" tab
2. View scaling events
3. Check timestamp and reason
4. Review resource usage before/after

### Step 2: Create Scaling Alerts

1. Go to "Alerts" tab
2. Create alert for scaling events:
   - **Name**: Scaling Alert
   - **Condition**: Scaling event occurs
   - **Notification**: Email or Slack
3. Test alert

### Step 3: Monitor Scaling Metrics

Track scaling metrics:

```
Metric                  Description
Scale Up Events         Number of times scaled up
Scale Down Events       Number of times scaled down
Average Instances       Average number of instances
Peak Instances          Maximum instances used
Scaling Latency         Time to scale up/down
```

### Step 4: Analyze Scaling Patterns

1. Review scaling history
2. Identify peak usage times
3. Identify scaling bottlenecks
4. Optimize scaling policies

### Step 5: Create Scaling Dashboard

Create dashboard to visualize:

- Current instance count
- CPU usage trend
- Memory usage trend
- Request rate trend
- Scaling events timeline

---

## Load Testing

### Step 1: Set Up Load Testing Environment

```bash
# Install load testing tools
pip install locust

# Create load test script
cat > load_test.py << 'EOF'
from locust import HttpUser, task, between

class APIUser(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def health_check(self):
        self.client.get("/health")
    
    @task
    def get_goals(self):
        self.client.get("/api/v1/goals")
    
    @task
    def create_goal(self):
        self.client.post("/api/v1/goals", json={
            "name": "Test Goal",
            "keywords": ["test"],
            "locations": ["US"]
        })
EOF
```

### Step 2: Run Load Test

```bash
# Run load test
locust -f load_test.py \
  --headless \
  -u 100 \
  -r 10 \
  -t 60s \
  --host=https://api.yourdomain.com

# Parameters:
# -u 100: 100 concurrent users
# -r 10: Spawn 10 users per second
# -t 60s: Run for 60 seconds
```

### Step 3: Monitor Scaling During Load Test

1. Start load test
2. Watch Railway dashboard
3. Monitor scaling events
4. Check resource usage
5. Verify scaling works correctly

### Step 4: Analyze Load Test Results

1. Review response times
2. Check error rate
3. Verify scaling events
4. Identify bottlenecks
5. Adjust scaling policies if needed

### Step 5: Performance Benchmarks

Establish performance benchmarks:

```
Metric                  Target
Response Time (p50)     <100ms
Response Time (p95)     <500ms
Response Time (p99)     <1000ms
Error Rate              <1%
Throughput              >100 req/s
Max Concurrent Users    1000
```

---

## Troubleshooting

### Scaling Not Triggering

**Problem**: Auto-scaling not triggering when metrics exceed threshold

**Solution**:
1. Verify scaling policy is enabled
2. Check metric threshold value
3. Verify cooldown period has passed
4. Check scaling limits (min/max instances)
5. Review scaling logs

### Scaling Too Aggressive

**Problem**: Application scaling up/down too frequently

**Solution**:
1. Increase cooldown period
2. Adjust threshold values
3. Use different scaling metrics
4. Implement scaling stabilization
5. Review scaling history

### Scaling Too Slow

**Problem**: Application not scaling fast enough during traffic spikes

**Solution**:
1. Decrease cooldown period
2. Lower threshold values
3. Increase max instances
4. Use predictive scaling
5. Pre-warm instances

### High Cost Due to Scaling

**Problem**: Scaling causing high infrastructure costs

**Solution**:
1. Reduce max instances
2. Increase threshold values
3. Increase cooldown period
4. Optimize application performance
5. Use reserved instances

### Uneven Load Distribution

**Problem**: Load not distributed evenly across instances

**Solution**:
1. Verify load balancer configuration
2. Check instance health
3. Review connection pooling
4. Verify session affinity settings
5. Check for sticky sessions

---

## Scaling Best Practices

### 1. Set Appropriate Thresholds

- CPU: 70-80%
- Memory: 75-85%
- Request Rate: Based on capacity testing

### 2. Use Multiple Metrics

Don't rely on single metric:
- Combine CPU and memory
- Include request rate
- Monitor response time

### 3. Implement Gradual Scaling

- Scale up quickly (60 seconds)
- Scale down slowly (300 seconds)
- Prevents thrashing

### 4. Monitor Scaling Events

- Track scaling frequency
- Analyze scaling patterns
- Adjust policies based on data

### 5. Test Scaling Regularly

- Run load tests monthly
- Verify scaling works
- Update benchmarks
- Train team on scaling

### 6. Plan for Peak Load

- Identify peak usage times
- Pre-scale before peaks
- Use predictive scaling
- Reserve capacity

### 7. Document Scaling Configuration

- Document all policies
- Record threshold values
- Note cooldown periods
- Explain scaling decisions

---

## Scaling Configuration Checklist

Before deploying to production:

- [ ] Min/max instances configured
- [ ] CPU threshold set (70%)
- [ ] Memory threshold set (80%)
- [ ] Request rate threshold set
- [ ] Cooldown periods configured
- [ ] Resource limits set
- [ ] Scaling alerts configured
- [ ] Load testing completed
- [ ] Performance benchmarks established
- [ ] Scaling policies documented
- [ ] Team trained on scaling
- [ ] Monitoring dashboard created

---

## References

- [Railway Scaling Documentation](https://docs.railway.app/scaling)
- [Kubernetes Horizontal Pod Autoscaling](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/)
- [Load Testing with Locust](https://locust.io/)
- [Performance Testing Best Practices](https://www.perfmatrix.com/performance-testing-best-practices/)

---

**Last Updated**: 2024  
**Version**: 1.0  
**Status**: Production Ready
