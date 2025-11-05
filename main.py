import streamlit as st
import os
from storage_utils import generate_presigned_url, generate_presigned_put_url
import requests

# Configure Streamlit page
st.set_page_config(
    page_title="Hello World App",
    page_icon="👋",
    layout="wide"
)

# Additional session state management for Cloud Run
if 'initialized' not in st.session_state:
    st.session_state.initialized = True

# Add some debugging information
st.title("Hello World! 👋")
st.write("This is a simple Streamlit app running on Google Cloud Run.")

# Show environment info for debugging
with st.expander("Debug Information"):
    st.write(f"**PORT:** {os.getenv('PORT', '8080')}")
    st.write(f"**Environment Variables:**")
    for key, value in os.environ.items():
        if 'STREAMLIT' in key or 'PORT' in key:
            st.write(f"- {key}: {value}")

st.button("Click me!")

uploaded_file = st.file_uploader("Choose a file")
if uploaded_file is not None:
    st.write(f"File name: {uploaded_file.name}")
    st.write(f"File size: {uploaded_file.size} bytes")

# Download with Signed URL Section
st.header("📥 Download File with Signed URL")

bucket_name = "signed-url-bucket-willseff"
object_name = "Screen_Shot_2023-07-20_at_1.jpeg"

col1, col2 = st.columns(2)

with col1:
    st.write(f"**Bucket:** `{bucket_name}`")
    st.write(f"**File:** `{object_name}`")
    
    expiration_minutes = st.slider("URL Expiration (minutes)", min_value=1, max_value=60, value=5)
    expiration_seconds = expiration_minutes * 60

with col2:
    if st.button("Generate Signed URL & Download"):
        try:
            with st.spinner("Generating signed URL..."):
                # Generate the signed URL
                signed_url = generate_presigned_url(bucket_name, object_name, expiration_seconds)
                
                st.success("✅ Signed URL generated successfully!")
                
                # Display the URL (truncated for security)
                url_display = signed_url[:100] + "..." if len(signed_url) > 100 else signed_url
                st.code(url_display)
                
                # Create download button
                with st.spinner("Downloading file..."):
                    response = requests.get(signed_url)
                    if response.status_code == 200:
                        st.download_button(
                            label="📥 Download File",
                            data=response.content,
                            file_name=object_name,
                            mime="image/jpeg"
                        )
                        st.info(f"File ready for download! URL expires in {expiration_minutes} minutes.")
                    else:
                        st.error(f"Failed to download file. Status code: {response.status_code}")
                        
        except Exception as e:
            st.error(f"Error generating signed URL: {str(e)}")
            st.write("Make sure your service account has the necessary permissions.")

# Upload with Signed PUT URL Section
st.header("📤 Upload File with Signed PUT URL")

upload_col1, upload_col2 = st.columns(2)

with upload_col1:
    st.write(f"**Upload Bucket:** `{bucket_name}`")
    
    uploaded_file = st.file_uploader(
        "Choose a file to upload to Google Cloud Storage",
        type=['jpg', 'jpeg', 'png', 'gif', 'pdf', 'txt', 'csv']
    )
    
    if uploaded_file is not None:
        st.write(f"**Selected File:** `{uploaded_file.name}`")
        st.write(f"**File Size:** {uploaded_file.size:,} bytes")
        st.write(f"**Content Type:** `{uploaded_file.type}`")

with upload_col2:
    if uploaded_file is not None:
        # Option to specify custom path or use original filename
        use_custom_path = st.checkbox("Use custom path in bucket")
        
        if use_custom_path:
            custom_path = st.text_input(
                "Custom path in bucket", 
                value=f"uploads/{uploaded_file.name}",
                help="e.g., uploads/myfile.jpg or folder/subfolder/file.pdf"
            )
            upload_path = custom_path
        else:
            upload_path = f"uploads/{uploaded_file.name}"
        
        st.write(f"**Upload Path:** `{upload_path}`")
        
        upload_expiration_minutes = st.slider(
            "PUT URL Expiration (minutes)", 
            min_value=1, 
            max_value=60, 
            value=10,
            key="upload_expiration"
        )
        upload_expiration_seconds = upload_expiration_minutes * 60
        
        if st.button("🚀 Upload to Google Cloud Storage", type="primary"):
            try:
                with st.spinner("Generating signed PUT URL..."):
                    # Generate the signed PUT URL
                    put_url = generate_presigned_put_url(
                        bucket_name, 
                        upload_path,
                        content_type=uploaded_file.type,
                        expiration=upload_expiration_seconds
                    )
                    
                    st.success("✅ PUT URL generated successfully!")
                
                with st.spinner("Uploading file to Google Cloud Storage..."):
                    # Upload the file using the PUT URL
                    response = requests.put(
                        put_url,
                        data=uploaded_file.getvalue(),
                        headers={'Content-Type': uploaded_file.type}
                    )
                    
                    if response.status_code == 200:
                        st.success("🎉 File uploaded successfully to Google Cloud Storage!")
                        st.info(f"**File Location:** `gs://{bucket_name}/{upload_path}`")
                        
                        # Option to generate a download URL for the uploaded file
                        if st.button("Generate Download URL for Uploaded File"):
                            try:
                                download_url = generate_presigned_url(bucket_name, upload_path, 3600)
                                st.success("Download URL generated!")
                                st.code(download_url[:100] + "..." if len(download_url) > 100 else download_url)
                                
                                # Create download button for the uploaded file
                                download_response = requests.get(download_url)
                                if download_response.status_code == 200:
                                    st.download_button(
                                        label="📥 Download Uploaded File",
                                        data=download_response.content,
                                        file_name=uploaded_file.name,
                                        mime=uploaded_file.type
                                    )
                            except Exception as e:
                                st.error(f"Error generating download URL: {str(e)}")
                                
                    else:
                        st.error(f"❌ Upload failed with status code: {response.status_code}")
                        st.write("**Response details:**")
                        st.code(response.text)
                        
            except Exception as e:
                st.error(f"❌ Error during upload process: {str(e)}")
                st.write("Make sure your service account has the necessary permissions.")

st.divider()

# Health check indicator
st.success("✅ App is running successfully!")
