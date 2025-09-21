import openpyxl

# Load the workbook
workbook = openpyxl.load_workbook("test.xlsx")

# Select the sheet by name
sheet = workbook["Sheet1"]

# Initialize an empty list to store the data
data_list = []

# Iterate through rows and columns and append the cell values to the list
for row in sheet.iter_rows(min_row=1, values_only=True):
    channelDictionary = {'link': row[0],'m3u8' : row[1],'Name' : row[2],'Country' : row[3], 'Type' : row[4],'Disabled?' : row[5], "NotWorking?" : row[6], "Dubious?" : row[7], "NoChannelName?" : row[8], "Delete?" : row[9]}
    data_list.append(channelDictionary)

# Close the workbook
workbook.close()

for item in data_list:
    print(item)
