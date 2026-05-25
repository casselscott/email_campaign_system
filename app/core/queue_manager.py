from queue import Queue


email_queue = Queue()


def add_to_queue(recipient_data):

    email_queue.put(recipient_data)


def get_queue():

    return email_queue