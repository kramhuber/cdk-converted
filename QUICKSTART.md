# Quick Start Guide

Get your CloudFormation resources under Pulumi management in 5 minutes.

## Prerequisites

- Pulumi CLI installed
- AWS credentials configured (via ESC environment `neo-demo/aws-oidc/aws-dev`)
- Python 3.8 or later

## Steps

### 1. Initialize Stack

```bash
# Create a new stack
pulumi stack init dev

# Configure AWS region
pulumi config set aws:region us-west-2

# Add ESC environment for AWS credentials
pulumi config env add neo-demo/aws-oidc/aws-dev
```

### 2. Install Dependencies

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Import Resources with Pulumi Up

The program is already configured with `import_` options for all existing resources. Simply run:

```bash
# This will import all resources automatically
pulumi up
```

Pulumi will:
- Detect that resources need to be imported
- Import each resource into Pulumi state
- Show you a preview of what will be imported
- Ask for confirmation before proceeding

**Expected output**: You'll see messages like "importing (i-0c2a217b42df6ed9d)" for each resource.

### 4. Verify

After the import completes, run a preview to ensure everything is stable:

```bash
# Should show no changes
pulumi preview
```

Expected output: "No changes required" or only minor tag updates.

### 5. View Outputs

```bash
# See all exported values
pulumi stack output
```

## What You Get

After completing these steps:

- ✅ All CloudFormation resources imported into Pulumi
- ✅ Infrastructure now manageable via Pulumi
- ✅ No downtime or resource recreation
- ✅ Ready for future infrastructure changes

## Alternative: Manual Import Script

If you prefer to import resources manually before running `pulumi up`, you can still use the import script:

```bash
# Make script executable (if not already)
chmod +x import-resources.sh

# Run the import script
./import-resources.sh
```

However, this is **no longer necessary** since the program now uses `import_` options.

## Common Issues

### Import Shows "Already Exists"

**Problem**: Resource already exists in Pulumi state

**Solution**: This is fine! It means the resource was already imported. Continue with `pulumi up`.

### Preview Shows Tag Changes

**Problem**: `pulumi preview` shows tag updates after import

**Solution**: This is normal. The program adds management tags. Review and apply with `pulumi up`.

### IAM Role Mismatch

**Problem**: IAM role or instance profile import fails

**Solution**: The program is configured with the correct CloudFormation-created IAM resources:
- Role: `EC2-Dev-EC2serverEc2Role6775A3D4-jsCQCjG9F7Wr`
- Instance Profile: `EC2-Dev-EC2InstanceInstanceProfile2CAA3051-V5vbSF5W3dvn`

If these don't match your environment, update the `import_` values in `__main__.py`.

## Next Steps

1. **Test Changes**: Make a small change (e.g., add a tag) and run `pulumi up`
2. **Set Up CI/CD**: Integrate Pulumi into your deployment pipeline
3. **Add Policies**: Implement Pulumi Policy as Code for compliance
4. **Expand**: Add more infrastructure using Pulumi

## Need Help?

- See `MIGRATION.md` for detailed documentation
- Check `SUMMARY.md` for an overview of what's included
- Review `__main__.py` for the actual infrastructure code

## Clean Up CloudFormation (Optional)

Once everything works in Pulumi, you can remove the CloudFormation stack:

```bash
# Delete stack but RETAIN resources (important!)
aws cloudformation delete-stack --stack-name EC2-Dev --retain-resources
```

⚠️ **Warning**: Make sure to use `--retain-resources` to avoid deleting your infrastructure!
