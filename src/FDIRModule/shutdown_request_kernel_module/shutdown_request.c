/**
 * Copyright 2025 Japan Aerospace Exploration Agency (JAXA)
 * 
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 * 
 *     http://www.apache.org/licenses/LICENSE-2.0
 * 
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 * SPDX-License-Identifier: Apache-2.0
 */

#include <linux/module.h> // included for all kernel modules
#include <linux/init.h> // included for __init and __exit macros
#include <linux/kernel.h> // included for KERN_INFO
#include <linux/proc_fs.h> // file operations
#include <linux/uaccess.h>
#define BUFSIZE  100

MODULE_LICENSE("GPL v2");
MODULE_DESCRIPTION("shutdown_request module");

/* shutdown_request initial value */
static int  shutdown_request = 0;

static int shutdown_request_open(struct inode *inode, struct  file *file) {
	printk( KERN_INFO "open shutdown_request module\n");
	return 0;
}

static ssize_t shutdown_request_write(struct file *file, const char __user *ubuf, size_t count, loff_t *ppos) 
{
	char buf[BUFSIZE];
	int len = 0;
	printk( KERN_INFO "write shutdown_request handler\n");
	if(*ppos > 0 || count > BUFSIZE)
		return -EFAULT;
	if(copy_from_user(buf, ubuf, count))
		return -EFAULT;
	if(sscanf(buf,"%d",&shutdown_request) != 1)
		return -EFAULT;
	len = strlen(buf);
	*ppos = len;
	return len;
}

static ssize_t shutdown_request_read(struct file *file, char __user *ubuf, size_t count, loff_t *ppos) 
{
	char buf[BUFSIZE];
	int len = 0;
	printk( KERN_INFO "read shutdown_request handler\n");
	if(*ppos > 0 || count < BUFSIZE)
		return 0;
	len += sprintf(buf, "shutdown_request = %d\n", shutdown_request);
	
	if(copy_to_user(ubuf, buf, len))
		return -EFAULT;
	*ppos = len;
	return len;
}

static const struct proc_ops shutdown_request_ops = 
{
    .proc_open = shutdown_request_open,
	.proc_read = shutdown_request_read,
	.proc_write = shutdown_request_write,
};

static int __init shutdown_request_init(void) {
    printk(KERN_INFO "shutdown_request module is loaded\n");
    proc_create("shutdown_request", 0660, NULL, &shutdown_request_ops);
    return 0;
}

static void __exit shutdown_request_exit(void) {
    printk(KERN_INFO "shutdown_request module is removed\n");
    remove_proc_entry("shutdown_request", NULL);
}

module_init(shutdown_request_init);
module_exit(shutdown_request_exit);
