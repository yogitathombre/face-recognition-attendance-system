-- Update existing employee names to Maharashtrian names
-- Run this script to change names to Maharashtrian names

-- Update names based on user ID
UPDATE users SET name = 'Rajesh Patil' WHERE id = 1;
UPDATE users SET name = 'Priya Deshmukh' WHERE id = 2;
UPDATE users SET name = 'Amit Kulkarni' WHERE id = 3;
UPDATE users SET name = 'Sneha Joshi' WHERE id = 4;
UPDATE users SET name = 'Vikram Pawar' WHERE id = 5;
UPDATE users SET name = 'Ananya Shinde' WHERE id = 6;
UPDATE users SET name = 'Rahul Jadhav' WHERE id = 7;
UPDATE users SET name = 'Kavya Bhosale' WHERE id = 8;
UPDATE users SET name = 'Arjun Gaikwad' WHERE id = 9;
UPDATE users SET name = 'Pooja Sawant' WHERE id = 10;
UPDATE users SET name = 'Karthik Deshpande' WHERE id = 11;
UPDATE users SET name = 'Divya Kale' WHERE id = 12;
UPDATE users SET name = 'Sanjay Mane' WHERE id = 13;
UPDATE users SET name = 'Meera Wagh' WHERE id = 14;
UPDATE users SET name = 'Aditya Rane' WHERE id = 15;
UPDATE users SET name = 'Riya Salunkhe' WHERE id = 16;
UPDATE users SET name = 'Rohan Kamble' WHERE id = 17;
UPDATE users SET name = 'Ishita Chavan' WHERE id = 18;
UPDATE users SET name = 'Nikhil Ghatge' WHERE id = 19;
UPDATE users SET name = 'Shreya Naik' WHERE id = 20;

-- Verify the changes
SELECT id, name, email FROM users ORDER BY id;
