# Postman Import Guide

This guide shows you how to import the DDI API Postman collection and environment into Postman.

## Prerequisites

- Postman installed on your computer
- DDI API services running locally
- Sample data loaded

## Import Steps

### Step 1: Download Files

Download these files to your computer:
- `ddi-collection.json` - Main collection file
- `ddi-environment-local.json` - Local environment file

### Step 2: Import Collection

1. **Open Postman**
2. **Click Import button** (top-left corner)
3. **Select Files tab**
4. **Click Upload Files**
5. **Select `ddi-collection.json`**
6. **Click Import**

### Step 3: Import Environment

1. **Click Import button again**
2. **Select Files tab**
3. **Click Upload Files**
4. **Select `ddi-environment-local.json`**
5. **Click Import**

### Step 4: Set Environment

1. **Click environment dropdown** (top-right corner)
2. **Select "DDI API - Local"**
3. **Verify variables are loaded**

## Verification

### Check Collection
- You should see "DDI API Collection" in the left sidebar
- Expand the collection to see folders and requests

### Check Environment
- Environment dropdown should show "DDI API - Local"
- Variables should be visible in the environment panel

### Test Connection
1. **Select "Health Check" request**
2. **Click Send button**
3. **Verify response shows status "ok"**

## Quick Test

### Run Health Check
1. Select **Health Check** → **Health Check**
2. Click **Send**
3. Should return: `{"status": "ok", "services": {"neptune": "ok", "bedrock": "ok"}}`

### Run DDI Analysis
1. Select **Drug-Drug Interactions** → **Analyze DDI (POST) - Aspirin + Warfarin**
2. Click **Send**
3. Should return evidence and summary for Aspirin + Warfarin interaction

### Run Drug Listing
1. Select **Drug Management** → **List All Drugs**
2. Click **Send**
3. Should return list of 6 drugs

## Troubleshooting

### Import Issues

#### Collection Not Importing
- Check file format (should be JSON)
- Verify file is not corrupted
- Try importing one file at a time

#### Environment Not Importing
- Check file format (should be JSON)
- Verify environment name is unique
- Try importing environment first, then collection

### Connection Issues

#### Services Not Running
```bash
cd local
make up
```

#### Data Not Loaded
```bash
cd data/sample
python load_ddi_simple.py
```

#### Port Conflicts
- Check if ports 8080, 8182, 8090 are available
- Stop conflicting services
- Restart Docker containers

### Environment Issues

#### Variables Not Loading
1. Click environment dropdown
2. Select "DDI API - Local"
3. Check if variables are visible
4. If not, re-import environment

#### Wrong Base URL
1. Click environment dropdown
2. Click "Edit" (pencil icon)
3. Change `base_url` to correct value
4. Click "Save"

## Alternative Import Methods

### Method 1: Copy-Paste
1. Open `ddi-collection.json` in a text editor
2. Copy all content
3. In Postman, click Import → Raw Text
4. Paste content and click Import

### Method 2: Drag and Drop
1. Open Postman
2. Drag `ddi-collection.json` into Postman window
3. Drag `ddi-environment-local.json` into Postman window

### Method 3: URL Import (if hosted)
1. Click Import button
2. Select Link tab
3. Enter collection URL
4. Enter environment URL
5. Click Import

## Next Steps

After successful import:

1. **Explore the Collection**
   - Browse through different folders
   - Check request examples
   - Review test scripts

2. **Run Tests**
   - Use Collection Runner for automated testing
   - Run individual requests for manual testing
   - Check test results and assertions

3. **Customize**
   - Modify environment variables
   - Add new requests
   - Create additional test scripts

4. **Share with Team**
   - Export collection and environment
   - Share via version control
   - Document any customizations

## Support

If you encounter issues:

1. Check the main README.md for troubleshooting
2. Verify all services are running
3. Check Postman console for error messages
4. Review API logs for server-side issues
